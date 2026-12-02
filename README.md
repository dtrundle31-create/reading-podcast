# Dan's Reading List

A personal podcast of spoken summaries and readings. GitHub Pages serves it from the `main` branch (site root):

- Site: <https://dtrundle31-create.github.io/reading-podcast/>
- Feed: <https://dtrundle31-create.github.io/reading-podcast/feed.xml>

Subscribe in Podcast Addict by adding that feed address as an RSS podcast. Each item's show notes include a link to the source article. A short welcome episode is already in the repository, so the feed has something to play as soon as Pages is on.

## Adding an episode

Put one narration per file in `scripts/`. Use a `.md` or `.txt` file whose name is lowercase letters, numbers, and hyphens, for example `scripts/2026-11-12-some-article.md`. The filename becomes the audio filename (`episodes/2026-11-12-some-article.mp3`).

```markdown
---
title: A spoken title for the episode
source_url: https://example.com/the-article
author: Original author or site
date: 2026-11-12
---

Write the words that should be spoken.

Short paragraphs. Plain sentences. This is narration, not an outline.
The show notes will include the source link from source_url.
```

| Field | Required | Meaning |
| --- | --- | --- |
| `title` | yes | Episode title in the feed and on the site |
| `source_url` | yes | Absolute `http` or `https` link to the article. Included in the episode description |
| `author` | no | Original author or publication, if you know it |
| `date` | yes | Publication date, `YYYY-MM-DD` |
| `voice` | no | edge-tts voice name for this episode. Omit it to use the default below. |

`author` and `voice` may be omitted. The other three fields are required. The text after the closing `---` is the script that will be read aloud.

Commit the script to `main` (a merged pull request is enough). You do not generate audio yourself.

### Voices

If `voice` is set in the front matter, that voice is used. Otherwise:

- Earnings briefs use `en-US-AndrewMultilingualNeural`. A script is an earnings brief when its filename contains `-earnings` (for example `scripts/2026-11-17-hd-q3-2026-earnings.md`) or its title contains `Earnings Brief`.
- Every other script uses `en-US-AvaMultilingualNeural`.

These defaults apply only when an episode is synthesized. The build speaks a script only when its MP3 is missing or unusable, so episodes that already have audio keep that recording. Add `voice:` to a script only when you want to override the default for a new recording.

## What the pipeline does

The workflow [Build podcast](.github/workflows/build-podcast.yml) runs when a push to `main` changes `scripts/`, `tools/build_podcast.py`, or the workflow file, when someone starts it by hand from the Actions tab (`workflow_dispatch`), and every 30 minutes at :07 and :37 past the hour. Those minutes stay off the start of the hour, when GitHub often drops a scheduled run. The scheduled run does no synthesis when every script already has a usable MP3.

For every script that does not already have a usable MP3, it synthesizes speech with [edge-tts](https://github.com/rany2/edge-tts). The voice is the script's `voice` field when that is set; otherwise an earnings brief uses `en-US-AndrewMultilingualNeural` and any other script uses `en-US-AvaMultilingualNeural` (see [Voices](#voices)). That service needs no API key. Scripts longer than about 2,400 characters are split on sentence boundaries, spoken in chunks, and joined with ffmpeg into one MP3 under `episodes/`. ffmpeg then appends five seconds of silence to the end of that new file, for every voice. The feed's `itunes:duration` and enclosure length are read from the finished MP3, so they include the silence. Each chunk attempt is cancelled after 75 seconds and the speech process is killed after 90 seconds, so a hung request falls through to the existing retry and, if it still produces no audio, the split into shorter parts. Existing MP3s are not synthesized again and are not given this trailing silence.

A run publishes at most 4 new episodes. After each finished episode it commits that MP3 plus the updated `feed.xml` and `index.html` and pushes to `main`, using `git pull --rebase` first so a concurrent publish is kept. If scripts are still missing audio and this run published at least one episode, it starts another run with `workflow_dispatch`. Pushes made with the workflow token do not start the push trigger. When dispatch is refused, the half-hour schedule continues the backlog.

Existing episode files are left as they are. To re-record an episode, delete its MP3 and run the workflow again (push a script change, or use **Run workflow**). Removing a script drops that episode from the feed and deletes its MP3 on the next run.

The bot commit does not start a push run: it uses the workflow `GITHUB_TOKEN` (which does not trigger `push` workflows), it does not touch `scripts/` or `tools/build_podcast.py`, and the message contains `[skip ci]`.

Artwork is `cover.png` (2000×2000). Replace that file if you want different cover art. It must stay a square PNG between 1400 and 3000 pixels on a side.

## GitHub settings

Two settings have to be on before Podcast Addict can fetch the feed. Both are one-time clicks in the repository settings.

1. **Pages.** Settings → Pages → Build and deployment → Source: **Deploy from a branch**. Branch: **main**, folder: **/ (root)**. Save. The site URL above is the project page for this repository.
2. **Actions write access.** Settings → Actions → General → Workflow permissions → **Read and write permissions**. Save. The workflow asks for `contents: write` and `actions: write`, and GitHub only grants those if the repository allows Actions to write. `actions: write` is what lets a finished run start the next one with `workflow_dispatch`. If `main` is protected, let the GitHub Actions bot push to `main`, or the feed commit will be rejected.

No secrets or API keys are required. `.nojekyll` is present so Pages serves the files as they are committed.
