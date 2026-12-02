#!/usr/bin/env python3
"""Generate episode MP3s, feed.xml, and index.html from scripts/."""

from __future__ import annotations

import argparse
import asyncio
import html
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.etree import ElementTree as ET

import edge_tts
from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
EPISODES_DIR = ROOT / "episodes"
FEED_PATH = ROOT / "feed.xml"
INDEX_PATH = ROOT / "index.html"
COVER_PATH = ROOT / "cover.png"

BASE_URL = "https://dtrundle31-create.github.io/reading-podcast"
# Defaults when a script does not set `voice`. An explicit front-matter voice
# always wins. Earnings briefs use Andrew; articles and other scripts use Ava.
ARTICLE_VOICE = "en-US-AvaMultilingualNeural"
EARNINGS_VOICE = "en-US-AndrewMultilingualNeural"
# Stay under the speech service's per-request byte limit and split on sentences.
MAX_CHUNK_CHARS = 2400
# Silence after the last spoken word of a newly synthesized episode.
# Existing published MP3s are not opened by this path, so they stay as they are.
TRAILING_SILENCE_SECONDS = 5
# The library receive timeout does not stop a socket the service leaves open.
# Cancel the attempt itself, and kill the process if that cancellation does not
# return. Run 46455366845 sat 9-64 minutes on a single "No audio was received".
CHUNK_ATTEMPT_TIMEOUT_SECONDS = 75
CHUNK_TIMEOUT_SECONDS = 90
TITLE = "Dan's Reading List"
DESCRIPTION = (
    "Spoken summaries and readings of articles from Dan's reading list."
)
AUTHOR = "Dan"
LANGUAGE = "en-us"
CATEGORY = "Arts"
SUBCATEGORY = "Books"

ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM_NS = "http://www.w3.org/2005/Atom"
CONTENT_NS = "http://purl.org/rss/1.0/modules/content/"

EPISODE_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONT_MATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", re.DOTALL)
ABBREVIATIONS = {
    "mr.",
    "mrs.",
    "ms.",
    "dr.",
    "prof.",
    "sr.",
    "jr.",
    "st.",
    "vs.",
    "e.g.",
    "i.e.",
    "u.s.",
    "u.k.",
    "a.m.",
    "p.m.",
    "fig.",
    "no.",
}


@dataclass
class Episode:
    script_path: Path
    episode_id: str
    title: str
    source_url: str
    author: str
    published: datetime
    body: str
    audio_path: Path
    voice: str
    duration: float = 0.0
    nbytes: int = 0


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


class SynthesisError(RuntimeError):
    """One episode could not be synthesized. Other episodes can still be published."""


def xml_text(value: str) -> str:
    return html.escape(value, quote=False)


def xml_attr(value: str) -> str:
    return html.escape(value, quote=True)


def cdata(value: str) -> str:
    return "<![CDATA[" + value.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def absolute_url(relative: str) -> str:
    return BASE_URL.rstrip("/") + "/" + relative.lstrip("/")


def parse_front_matter(path: Path) -> tuple[dict[str, str], str]:
    raw = path.read_text(encoding="utf-8-sig")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    match = FRONT_MATTER_RE.match(raw)
    if match is None:
        fail(f"{path.name}: file must start with --- front matter")
    meta: dict[str, str] = {}
    for line_number, line in enumerate(match.group(1).splitlines(), start=2):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in line:
            fail(f"{path.name}:{line_number}: expected 'key: value'")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        meta[key] = value
    return meta, match.group(2).strip()


def require_http_url(path: Path, value: str) -> str:
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        fail(f"{path.name}: source_url must be an absolute http(s) URL")
    return value


def is_earnings_brief(path: Path, title: str) -> bool:
    """True when the filename contains ``-earnings`` or the title contains ``Earnings Brief``."""
    return "-earnings" in path.name or "Earnings Brief" in title


def select_voice(path: Path, title: str, requested: str) -> str:
    """Voice for a new synthesis. Front matter wins; otherwise earnings vs article."""
    explicit = requested.strip()
    if explicit:
        return explicit
    if is_earnings_brief(path, title):
        return EARNINGS_VOICE
    return ARTICLE_VOICE


def load_episode(path: Path) -> Episode:
    if not EPISODE_ID_RE.fullmatch(path.stem):
        fail(
            f"{path.name}: filename must be lowercase letters, numbers, and hyphens "
            "(example: 2026-11-11-welcome.md)"
        )
    meta, body = parse_front_matter(path)
    missing = [key for key in ("title", "source_url", "date") if not meta.get(key)]
    if missing:
        fail(f"{path.name}: missing front matter: {', '.join(missing)}")
    title = " ".join(meta["title"].split())
    if not title:
        fail(f"{path.name}: title is empty")
    try:
        day = datetime.strptime(meta["date"], "%Y-%m-%d")
    except ValueError:
        fail(f"{path.name}: date must be YYYY-MM-DD")
    published = day.replace(hour=12, tzinfo=timezone.utc)
    if not body:
        fail(f"{path.name}: narration is empty")
    voice = select_voice(path, title, meta.get("voice", ""))
    return Episode(
        script_path=path,
        episode_id=path.stem,
        title=title,
        source_url=require_http_url(path, meta["source_url"]),
        author=" ".join(meta.get("author", "").split()),
        published=published,
        body=body,
        audio_path=EPISODES_DIR / f"{path.stem}.mp3",
        voice=voice,
    )


def load_episodes() -> list[Episode]:
    if not SCRIPTS_DIR.is_dir():
        fail("scripts/ directory is missing")
    paths = [
        path
        for path in sorted(SCRIPTS_DIR.iterdir())
        if path.is_file()
        and path.suffix.lower() in {".md", ".txt"}
        and not path.name.startswith((".", "_"))
        and path.name.lower() != "readme.md"
    ]
    episodes = [load_episode(path) for path in paths]
    ids = [episode.episode_id for episode in episodes]
    if len(ids) != len(set(ids)):
        fail("two scripts resolve to the same episode id")
    episodes.sort(key=lambda episode: (episode.published, episode.episode_id), reverse=True)
    return episodes


def split_sentences(paragraph: str) -> list[str]:
    text = re.sub(r"\s+", " ", paragraph).strip()
    if not text:
        return []
    parts: list[str] = []
    start = 0
    index = 0
    while index < len(text):
        if text[index] in ".!?" and index + 1 < len(text) and text[index + 1] == " ":
            cursor = index + 1
            while cursor < len(text) and text[cursor] == " ":
                cursor += 1
            word = text[start : index + 1]
            last = word.split()[-1].lower() if word.split() else ""
            if text[index] == "." and last in ABBREVIATIONS:
                index += 1
                continue
            nxt = text[cursor] if cursor < len(text) else ""
            if nxt.isupper() or nxt in {'"', "“", "'", "‘", "("}:
                parts.append(text[start : index + 1].strip())
                start = cursor
                index = cursor
                continue
        index += 1
    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def split_long(sentence: str, limit: int) -> list[str]:
    if len(sentence) <= limit:
        return [sentence]
    pieces: list[str] = []
    buffer = ""
    for word in sentence.split():
        if len(word) > limit:
            if buffer:
                pieces.append(buffer)
                buffer = ""
            for offset in range(0, len(word), limit):
                pieces.append(word[offset : offset + limit])
            continue
        candidate = word if not buffer else f"{buffer} {word}"
        if buffer and len(candidate) > limit:
            pieces.append(buffer)
            buffer = word
        else:
            buffer = candidate
    if buffer:
        pieces.append(buffer)
    return pieces


def chunk_text(text: str, limit: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split narration into sentence-aligned chunks the speech service can take."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    sentences: list[str] = []
    for paragraph in re.split(r"\n\s*\n", normalized):
        sentences.extend(split_sentences(paragraph))
    chunks: list[str] = []
    buffer = ""
    for sentence in sentences:
        for piece in split_long(sentence, limit):
            candidate = piece if not buffer else f"{buffer} {piece}"
            if buffer and len(candidate) > limit:
                chunks.append(buffer)
                buffer = piece
            else:
                buffer = candidate
    if buffer:
        chunks.append(buffer)
    return [chunk.strip() for chunk in chunks if chunk.strip()]


def audio_ok(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size < 500:
        return False
    try:
        return mp3_duration_seconds(path) > 0.3
    except Exception:
        return False


def mp3_duration_seconds(path: Path) -> float:
    audio = MP3(path)
    length = float(audio.info.length or 0)
    if length <= 0:
        raise RuntimeError(f"{path.name} has no audio duration")
    return length


def format_duration(seconds: float) -> str:
    total = int(round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        fail(f"{path.name} is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    return int(width), int(height)


def check_cover() -> None:
    if not COVER_PATH.is_file():
        fail("cover.png is missing (podcast artwork, at least 1400x1400)")
    width, height = png_size(COVER_PATH)
    if width != height or width < 1400 or width > 3000:
        fail(f"cover.png must be a square PNG between 1400 and 3000 pixels (got {width}x{height})")


# The speech service often closes a turn without audio. A short retry usually
# recovers; if the same span keeps failing, speak it as two shorter parts.
SPEECH_ATTEMPTS = 4
MAX_SPLIT_DEPTH = 4


def split_in_half(text: str) -> tuple[str, str] | None:
    """Split narration near the middle, on a sentence boundary when there is one."""
    text = " ".join(text.split())
    if len(text) < 40:
        return None
    sentences = split_sentences(text)
    if len(sentences) >= 2:
        best_at = 1
        best_delta = abs(len(" ".join(sentences[:1])) - len(" ".join(sentences[1:])))
        for index in range(1, len(sentences)):
            left = " ".join(sentences[:index])
            right = " ".join(sentences[index:])
            delta = abs(len(left) - len(right))
            if delta < best_delta:
                best_at = index
                best_delta = delta
        left = " ".join(sentences[:best_at]).strip()
        right = " ".join(sentences[best_at:]).strip()
        if left and right:
            return left, right
    words = text.split()
    if len(words) < 2:
        return None
    midpoint = max(1, len(words) // 2)
    left = " ".join(words[:midpoint]).strip()
    right = " ".join(words[midpoint:]).strip()
    if not left or not right:
        return None
    return left, right


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(line_buffering=True)


def _kill_process_group(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        return
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            return


def speak_chunk_process(text: str, dest: Path, voice: str) -> None:
    """Speak one chunk in a child process so a hung socket can be killed.

    asyncio cancellation is not enough on its own: a websocket read that never
    returns also never notices that it was cancelled. The child applies
    ``asyncio.wait_for`` and this parent kills the process group at
    ``CHUNK_TIMEOUT_SECONDS`` if the child is still alive.
    """
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--speak-chunk",
        str(dest),
        voice,
    ]
    proc = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    try:
        _stdout, stderr = proc.communicate(
            text.encode("utf-8"),
            timeout=CHUNK_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as exc:
        _kill_process_group(proc)
        try:
            proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        dest.unlink(missing_ok=True)
        raise TimeoutError(f"no audio within {CHUNK_TIMEOUT_SECONDS}s") from exc
    if proc.returncode != 0:
        dest.unlink(missing_ok=True)
        detail = (stderr or b"").decode("utf-8", "replace").strip()
        last = detail.splitlines()[-1] if detail else f"speech process exited {proc.returncode}"
        raise RuntimeError(last)
    if not audio_ok(dest):
        dest.unlink(missing_ok=True)
        raise RuntimeError("synthesized file is not a playable MP3")


def speak_chunk_cli(dest: str, voice: str) -> None:
    configure_stdio()
    text = sys.stdin.buffer.read().decode("utf-8")
    dest_path = Path(dest)

    async def run() -> None:
        communicate = edge_tts.Communicate(
            text,
            voice,
            connect_timeout=20,
            receive_timeout=60,
        )
        try:
            await asyncio.wait_for(
                communicate.save(str(dest_path)),
                timeout=CHUNK_ATTEMPT_TIMEOUT_SECONDS,
            )
        except asyncio.TimeoutError as exc:
            dest_path.unlink(missing_ok=True)
            raise TimeoutError(
                f"no audio within {CHUNK_ATTEMPT_TIMEOUT_SECONDS}s"
            ) from exc

    try:
        asyncio.run(run())
    except Exception as exc:
        dest_path.unlink(missing_ok=True)
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


async def synthesize_chunk(text: str, dest: Path, voice: str, depth: int = 0) -> None:
    last_error: Exception | None = None
    for attempt in range(1, SPEECH_ATTEMPTS + 1):
        try:
            speak_chunk_process(text, dest, voice)
            return
        except Exception as exc:
            last_error = exc
            dest.unlink(missing_ok=True)
            if attempt == SPEECH_ATTEMPTS:
                break
            wait = 2 ** (attempt - 1)
            print(
                f"  attempt {attempt} failed ({exc}); retrying in {wait}s",
                file=sys.stderr,
            )
            await asyncio.sleep(wait)
    halves = split_in_half(text) if depth < MAX_SPLIT_DEPTH else None
    if halves is None:
        raise SynthesisError(f"text-to-speech failed for a chunk: {last_error}")
    print(
        f"  no audio after {SPEECH_ATTEMPTS} attempts; splitting into two shorter parts",
        file=sys.stderr,
    )
    left_path = dest.with_name(f"{dest.stem}-a.mp3")
    right_path = dest.with_name(f"{dest.stem}-b.mp3")
    try:
        await synthesize_chunk(halves[0], left_path, voice, depth + 1)
        await synthesize_chunk(halves[1], right_path, voice, depth + 1)
        concat_mp3([left_path, right_path], dest)
    finally:
        left_path.unlink(missing_ok=True)
        right_path.unlink(missing_ok=True)


def concat_mp3(parts: list[Path], dest: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SynthesisError("ffmpeg is required to join a long narration into one MP3")
    dest.parent.mkdir(parents=True, exist_ok=True)
    list_path = dest.with_name(f".{dest.stem}.concat.txt")
    tmp_out = dest.with_name(f".{dest.stem}.tmp.mp3")
    try:
        lines = []
        for part in parts:
            escaped = str(part.resolve()).replace("'", r"'\''")
            lines.append(f"file '{escaped}'")
        list_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        try:
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(list_path),
                    "-c:a",
                    "libmp3lame",
                    "-b:a",
                    "48k",
                    "-ar",
                    "24000",
                    "-ac",
                    "1",
                    str(tmp_out),
                ],
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            raise SynthesisError(
                f"ffmpeg could not join audio for {dest.name} (exit {exc.returncode})"
            ) from exc
        if not audio_ok(tmp_out):
            raise SynthesisError(f"joined audio for {dest.name} is not a playable MP3")
        os.replace(tmp_out, dest)
    finally:
        list_path.unlink(missing_ok=True)
        tmp_out.unlink(missing_ok=True)


def write_episode_mp3(parts: list[Path], dest: Path) -> None:
    """Join narration parts and append trailing silence in one encode.

    Only a newly synthesized episode is passed here. A playable MP3 that is
    already published is left untouched, so this does not re-render old audio.
    ``apad=pad_dur`` adds the silence after the speech. The feed reads duration
    and file size from ``dest`` after this returns.
    """
    if not parts:
        raise SynthesisError(f"{dest.name}: no audio to join")
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SynthesisError("ffmpeg is required to finish an episode MP3")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = dest.with_name(f".{dest.stem}.tmp.mp3")
    count = len(parts)
    if count == 1:
        filter_graph = f"[0:a]apad=pad_dur={TRAILING_SILENCE_SECONDS}[a]"
    else:
        labels = "".join(f"[{index}:a]" for index in range(count))
        filter_graph = (
            f"{labels}concat=n={count}:v=0:a=1,"
            f"apad=pad_dur={TRAILING_SILENCE_SECONDS}[a]"
        )
    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    for part in parts:
        command.extend(["-i", str(part)])
    command.extend(
        [
            "-filter_complex",
            filter_graph,
            "-map",
            "[a]",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "48k",
            "-ar",
            "24000",
            "-ac",
            "1",
            str(tmp_out),
        ]
    )
    try:
        try:
            subprocess.run(command, check=True)
        except subprocess.CalledProcessError as exc:
            raise SynthesisError(
                f"ffmpeg could not finish {dest.name} (exit {exc.returncode})"
            ) from exc
        if not audio_ok(tmp_out):
            raise SynthesisError(f"finished audio for {dest.name} is not a playable MP3")
        os.replace(tmp_out, dest)
    finally:
        tmp_out.unlink(missing_ok=True)


async def synthesize_episode(episode: Episode) -> None:
    chunks = chunk_text(episode.body)
    if not chunks:
        raise SynthesisError(f"{episode.script_path.name}: narration is empty")
    label = "chunk" if len(chunks) == 1 else "chunks"
    print(
        f"synthesize {episode.audio_path.name} "
        f"({len(chunks)} {label}, voice {episode.voice})"
    )
    with tempfile.TemporaryDirectory(prefix="episode-") as tmp:
        tmpdir = Path(tmp)
        parts: list[Path] = []
        for index, chunk in enumerate(chunks, start=1):
            part = tmpdir / f"chunk-{index:03d}.mp3"
            if len(chunks) > 1:
                print(f"  chunk {index}/{len(chunks)} ({len(chunk)} characters)")
            await synthesize_chunk(chunk, part, episode.voice)
            parts.append(part)
        write_episode_mp3(parts, episode.audio_path)


def pending_episodes(episodes: list[Episode], skip: set[str] | None = None) -> list[Episode]:
    """Scripts with no playable MP3, oldest first."""
    skipped = skip or set()
    pending = [
        episode
        for episode in episodes
        if episode.episode_id not in skipped and not audio_ok(episode.audio_path)
    ]
    pending.sort(key=lambda episode: (episode.published, episode.episode_id))
    return pending


def synthesize_missing(
    episodes: list[Episode],
    *,
    max_new: int,
    skip: set[str],
) -> tuple[list[Episode], tuple[Episode, SynthesisError] | None]:
    """Synthesize scripts that do not already have a usable MP3.

    A present, playable episode file is kept as-is, whatever voice the script
    would use if it were recorded again. Delete that MP3 to re-record.
    Oldest missing episodes go first. ``max_new`` of 0 means no limit.
    """
    EPISODES_DIR.mkdir(parents=True, exist_ok=True)
    targets = pending_episodes(episodes, skip)
    limit = len(targets) if max_new == 0 else max_new
    synthesized: list[Episode] = []
    for episode in targets:
        if len(synthesized) >= limit:
            break
        try:
            asyncio.run(synthesize_episode(episode))
        except SynthesisError as exc:
            episode.audio_path.unlink(missing_ok=True)
            return synthesized, (episode, exc)
        if not audio_ok(episode.audio_path):
            episode.audio_path.unlink(missing_ok=True)
            return synthesized, (
                episode,
                SynthesisError("synthesized file is not a playable MP3"),
            )
        synthesized.append(episode)
    return synthesized, None


def publish_feed(episodes: list[Episode]) -> list[Episode]:
    """Write feed.xml and index.html for every script that already has audio."""
    remove_orphan_audio(episodes)
    ready = [episode for episode in episodes if audio_ok(episode.audio_path)]
    if not ready:
        fail("no episode audio to publish")
    annotate_audio(ready)
    write_outputs(ready)
    validate_output(ready)
    return pending_episodes(episodes)


def remove_orphan_audio(episodes: list[Episode]) -> None:
    keep = {episode.episode_id for episode in episodes}
    if not EPISODES_DIR.is_dir():
        return
    for path in sorted(EPISODES_DIR.glob("*.mp3")):
        if path.stem not in keep:
            print(f"remove orphan {path.relative_to(ROOT)}")
            path.unlink()


def annotate_audio(episodes: list[Episode]) -> None:
    for episode in episodes:
        episode.duration = mp3_duration_seconds(episode.audio_path)
        episode.nbytes = episode.audio_path.stat().st_size


def narration_html(episode: Episode) -> str:
    paragraphs = []
    for paragraph in re.split(r"\n\s*\n", episode.body.strip()):
        text = " ".join(paragraph.split())
        if text:
            paragraphs.append(f"<p>{html.escape(text, quote=False)}</p>")
    source = html.escape(episode.source_url, quote=True)
    paragraphs.append(
        f'<p>Source: <a href="{source}">{html.escape(episode.source_url, quote=False)}</a></p>'
    )
    if episode.author:
        paragraphs.append(f"<p>Author: {html.escape(episode.author, quote=False)}</p>")
    return "\n".join(paragraphs)


def plain_summary(episode: Episode) -> str:
    text = " ".join(episode.body.split())
    if len(text) > 3600:
        text = text[:3599].rsplit(" ", 1)[0] + "..."
    lines = [text, f"Source: {episode.source_url}"]
    if episode.author:
        lines.append(f"Author: {episode.author}")
    return "\n".join(lines)


def render_item(episode: Episode) -> str:
    media_url = absolute_url(f"episodes/{episode.episode_id}.mp3")
    description = narration_html(episode)
    summary = plain_summary(episode)
    author = episode.author or AUTHOR
    lines = [
        "    <item>",
        f"      <title>{xml_text(episode.title)}</title>",
        f"      <link>{xml_text(episode.source_url)}</link>",
        f"      <description>{cdata(description)}</description>",
        f"      <content:encoded>{cdata(description)}</content:encoded>",
        f"      <itunes:summary>{cdata(summary)}</itunes:summary>",
        f"      <itunes:author>{xml_text(author)}</itunes:author>",
        (
            f'      <enclosure url="{xml_attr(media_url)}" '
            f'length="{episode.nbytes}" type="audio/mpeg"/>'
        ),
        f'      <guid isPermaLink="true">{xml_text(media_url)}</guid>',
        f"      <pubDate>{format_datetime(episode.published, usegmt=True)}</pubDate>",
        f"      <itunes:duration>{format_duration(episode.duration)}</itunes:duration>",
        "      <itunes:explicit>false</itunes:explicit>",
        "      <itunes:episodeType>full</itunes:episodeType>",
        "    </item>",
    ]
    return "\n".join(lines)


def render_feed(episodes: list[Episode]) -> str:
    newest = max(episode.published for episode in episodes)
    home = absolute_url("")
    # absolute_url("") yields a trailing slash because of the join above.
    if not home.endswith("/"):
        home += "/"
    cover = absolute_url("cover.png")
    feed = absolute_url("feed.xml")
    items = "\n".join(render_item(episode) for episode in episodes)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="{ITUNES_NS}"
     xmlns:content="{CONTENT_NS}"
     xmlns:atom="{ATOM_NS}">
  <channel>
    <title>{xml_text(TITLE)}</title>
    <link>{xml_text(home)}</link>
    <description>{xml_text(DESCRIPTION)}</description>
    <language>{LANGUAGE}</language>
    <lastBuildDate>{format_datetime(newest, usegmt=True)}</lastBuildDate>
    <generator>reading-podcast</generator>
    <atom:link href="{xml_attr(feed)}" rel="self" type="application/rss+xml"/>
    <itunes:author>{xml_text(AUTHOR)}</itunes:author>
    <itunes:summary>{xml_text(DESCRIPTION)}</itunes:summary>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>episodic</itunes:type>
    <itunes:image href="{xml_attr(cover)}"/>
    <itunes:category text="{xml_attr(CATEGORY)}">
      <itunes:category text="{xml_attr(SUBCATEGORY)}"/>
    </itunes:category>
    <image>
      <url>{xml_text(cover)}</url>
      <title>{xml_text(TITLE)}</title>
      <link>{xml_text(home)}</link>
    </image>
{items}
  </channel>
</rss>
"""


def format_human_date(published: datetime) -> str:
    return f"{published.strftime('%B')} {published.day}, {published.year}"


def render_index(episodes: list[Episode]) -> str:
    feed = absolute_url("feed.xml")
    cards = []
    for episode in episodes:
        author = (
            f"\n      <p class=\"meta\">{html.escape(episode.author, quote=False)}</p>"
            if episode.author
            else ""
        )
        source = html.escape(episode.source_url, quote=True)
        cards.append(
            f"""    <article>
      <h3>{html.escape(episode.title, quote=False)}</h3>
      <p class="meta">{html.escape(format_human_date(episode.published), quote=False)}</p>{author}
      <p><a href="{source}">Source</a></p>
      <audio controls preload="metadata" src="episodes/{html.escape(episode.episode_id, quote=True)}.mp3"></audio>
    </article>"""
        )
    listing = "\n".join(cards)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(TITLE, quote=False)}</title>
  <link rel="alternate" type="application/rss+xml" title="{html.escape(TITLE, quote=True)}" href="feed.xml">
  <style>
    :root {{ color-scheme: light; }}
    body {{
      margin: 0 auto;
      max-width: 40rem;
      padding: 2rem 1.25rem 4rem;
      color: #1b2838;
      background: #f6f1e8;
      font: 1.05rem/1.5 Georgia, "Iowan Old Style", "Palatino Linotype", serif;
    }}
    h1 {{ font-size: 2rem; line-height: 1.2; margin-bottom: 0.25rem; }}
    h2 {{ font-size: 1.35rem; margin: 2rem 0 0; }}
    h3 {{ font-size: 1.25rem; margin: 0 0 0.25rem; }}
    a {{ color: #9a4322; }}
    img.cover {{ width: 8rem; height: 8rem; display: block; margin: 1.25rem 0; }}
    .feed {{
      padding: 0.75rem 1rem;
      background: #fff;
      border: 1px solid #e2d8c8;
      overflow-wrap: anywhere;
    }}
    article {{
      margin-top: 1.75rem;
      padding-top: 1.25rem;
      border-top: 1px solid #e2d8c8;
    }}
    .meta {{ margin: 0; color: #5c6b7a; font-family: "Segoe UI", sans-serif; font-size: 0.9rem; }}
    audio {{ width: 100%; margin-top: 0.75rem; }}
  </style>
</head>
<body>
  <h1>{html.escape(TITLE, quote=False)}</h1>
  <p>{html.escape(DESCRIPTION, quote=False)}</p>
  <img class="cover" src="cover.png" alt="Cover art for {html.escape(TITLE, quote=True)}">
  <p>Subscribe in Podcast Addict with this feed address:</p>
  <p class="feed"><a href="{html.escape(feed, quote=True)}">{html.escape(feed, quote=False)}</a></p>
  <h2>Episodes</h2>
{listing}
</body>
</html>
"""


def write_outputs(episodes: list[Episode]) -> None:
    feed = render_feed(episodes)
    if not feed.endswith("\n"):
        feed += "\n"
    page = render_index(episodes)
    if not page.endswith("\n"):
        page += "\n"
    FEED_PATH.write_text(feed, encoding="utf-8", newline="\n")
    INDEX_PATH.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {FEED_PATH.relative_to(ROOT)} ({len(episodes)} episodes)")
    print(f"wrote {INDEX_PATH.relative_to(ROOT)}")


def expect(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def validate_output(episodes: list[Episode]) -> None:
    check_cover()
    expect(FEED_PATH.is_file(), "feed.xml was not written")
    raw_feed = FEED_PATH.read_text(encoding="utf-8")
    expect(f'xmlns:itunes="{ITUNES_NS}"' in raw_feed, "itunes namespace missing")
    expect('xmlns:content="http://purl.org/rss/1.0/modules/content/"' in raw_feed, "content namespace missing")
    expect(f'xmlns:atom="{ATOM_NS}"' in raw_feed, "atom namespace missing")
    root = ET.fromstring(raw_feed)
    expect(root.tag == "rss" and root.attrib.get("version") == "2.0", "feed is not RSS 2.0")
    channel = root.find("channel")
    expect(channel is not None, "channel missing")
    assert channel is not None
    expect(channel.findtext("title") == TITLE, "channel title mismatch")
    expect(channel.findtext("description") == DESCRIPTION, "channel description mismatch")
    expect((channel.findtext("link") or "").startswith(BASE_URL), "channel link is not absolute")
    image = channel.find(f"{{{ITUNES_NS}}}image")
    expect(image is not None, "itunes:image missing")
    assert image is not None
    expect(image.attrib.get("href") == absolute_url("cover.png"), "itunes:image href mismatch")
    category = channel.find(f"{{{ITUNES_NS}}}category")
    expect(category is not None and category.attrib.get("text") == CATEGORY, "itunes:category missing")
    expect(channel.findtext(f"{{{ITUNES_NS}}}explicit") == "false", "itunes:explicit missing")
    self_link = channel.find(f"{{{ATOM_NS}}}link")
    expect(
        self_link is not None and self_link.attrib.get("href") == absolute_url("feed.xml"),
        "atom:link self href mismatch",
    )
    items = channel.findall("item")
    expect(len(items) == len(episodes), "feed item count does not match scripts")
    page = INDEX_PATH.read_text(encoding="utf-8")
    expect(absolute_url("feed.xml") in page, "index is missing the feed URL")
    for episode, item in zip(episodes, items):
        media_url = absolute_url(f"episodes/{episode.episode_id}.mp3")
        expect(item.findtext("title") == episode.title, f"{episode.episode_id}: title mismatch")
        enclosure = item.find("enclosure")
        expect(enclosure is not None, f"{episode.episode_id}: enclosure missing")
        assert enclosure is not None
        expect(enclosure.attrib.get("url") == media_url, f"{episode.episode_id}: enclosure url")
        expect(enclosure.attrib.get("type") == "audio/mpeg", f"{episode.episode_id}: enclosure type")
        expect(
            enclosure.attrib.get("length") == str(episode.audio_path.stat().st_size),
            f"{episode.episode_id}: enclosure length does not match the file",
        )
        expect(item.findtext("guid") == media_url, f"{episode.episode_id}: guid mismatch")
        expect(item.findtext("pubDate"), f"{episode.episode_id}: pubDate missing")
        expect(
            item.findtext(f"{{{ITUNES_NS}}}duration") == format_duration(episode.duration),
            f"{episode.episode_id}: itunes:duration mismatch",
        )
        description = item.findtext("description") or ""
        escaped_source = html.escape(episode.source_url, quote=True)
        expect(
            episode.source_url in description or escaped_source in description,
            f"{episode.episode_id}: description lacks source link",
        )
        expect(episode.title in page, f"index is missing {episode.title}")
        expect(audio_ok(episode.audio_path), f"{episode.episode_id}: MP3 failed validation")
    print("validated feed.xml, index.html, cover.png, and episode audio")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--max-new",
        type=int,
        default=0,
        help="Synthesize at most this many missing episodes. 0 means every missing episode.",
    )
    parser.add_argument(
        "--skip",
        default="",
        help="Comma-separated episode ids to leave for a later run.",
    )
    parser.add_argument(
        "--feed-only",
        action="store_true",
        help="Rebuild feed.xml and index.html from episode audio already on disk.",
    )
    parser.add_argument(
        "--count-pending",
        action="store_true",
        help="Print how many scripts lack a playable MP3 and exit.",
    )
    return parser.parse_args(argv)


def _result_line(kind: str, episode_id: str = "", detail: str = "") -> None:
    parts = ["RESULT", kind]
    if episode_id:
        parts.append(episode_id)
    if detail:
        parts.append(detail)
    print(" ".join(parts))


def main(argv: list[str] | None = None) -> None:
    # GitHub Actions captures stdout in blocks, which hid progress until the
    # job was cancelled. Line buffering makes each episode visible in the log.
    configure_stdio()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    check_cover()
    episodes = load_episodes()
    if not episodes:
        fail("no narration scripts found in scripts/")
    if args.count_pending:
        print(len(pending_episodes(episodes)))
        return
    if args.feed_only:
        pending = publish_feed(episodes)
        print(f"pending {len(pending)}")
        return
    if args.max_new < 0:
        fail("--max-new must be zero or greater")
    skip = {part.strip() for part in args.skip.split(",") if part.strip()}
    if args.max_new == 0:
        for episode in episodes:
            if audio_ok(episode.audio_path):
                print(f"keep {episode.audio_path.relative_to(ROOT)}")
    synthesized, failed = synthesize_missing(episodes, max_new=args.max_new, skip=skip)
    if failed is not None:
        episode, exc = failed
        message = " ".join(str(exc).split())
        if args.max_new == 0:
            fail(f"{episode.episode_id}: {message}")
        print(f"error: {episode.episode_id}: {message}", file=sys.stderr)
        if synthesized:
            publish_feed(episodes)
            for done in synthesized:
                _result_line(
                    "synthesized",
                    done.episode_id,
                    format_duration(done.duration),
                )
        _result_line("failed", episode.episode_id, message)
        return
    if args.max_new > 0 and not synthesized:
        _result_line("idle")
        return
    publish_feed(episodes)
    if args.max_new > 0:
        for done in synthesized:
            _result_line("synthesized", done.episode_id, format_duration(done.duration))
        return
    pending = pending_episodes(episodes)
    if pending:
        ids = ", ".join(episode.episode_id for episode in pending)
        fail(f"audio still missing for: {ids}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--speak-chunk":
        if len(sys.argv) != 4:
            fail("--speak-chunk expects the destination path and voice")
        speak_chunk_cli(sys.argv[2], sys.argv[3])
    else:
        main()
