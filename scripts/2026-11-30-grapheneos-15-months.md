---
title: After 15 months with GrapheneOS, I won't go back to stock Android
source_url: https://arstechnica.com/gadgets/2026/11/after-15-months-with-grapheneos-i-wont-go-back-to-stock-android/
author: Nick Indge, Ars Technica
date: 2026-11-30
---

After 15 months with GrapheneOS, I won't go back to stock Android. By Nick Indge, from Ars Technica, published November 30th, 2026.

Here's the writer's biggest complaint, right up front. When he's standing in line at the grocery store, he still reaches for the card in his wallet, not his phone. After 15 months of using GrapheneOS every day, first on a Pixel 9a and then on a Pixel 10, the one thing he really misses is tap-to-pay.

Everything else, he says, just works. His credit card and banking apps work. His messages work. The updates work. And the operating system isn't boring so much as transparent. Instead of feeling like a computer in his hand, with dozens of things fighting for his attention, it feels like a phone that runs on his terms.

Why did he switch in the first place? Indge describes himself as a lifelong tinkerer. He's the kind of person who installed early Windows Longhorn previews before Vista, and who unlocked the bootloader on an old D-Link Boxee Box just to try community firmware. He'd always been curious about projects like GrapheneOS, but never had a real push.

That push came in 2025, when Google announced that Android would start restricting sideloading of apps and would require developers to be verified. Google says those changes are about user safety and security. Critics, including a campaign called Keep Android Open, see them as Google tightening control over what used to be an open operating system. When Google controls where apps get installed, it has more chances to take a cut of sales and to collect data. Google did walk back parts of the plan after backlash. It still allows alternative app stores, and it has what it calls an Advanced Flow for installing apps from unverified developers. But developer verification has begun rolling out in four countries, with a worldwide expansion planned for 2027. For Indge, the announcement alone was enough of a nudge.

So what is GrapheneOS, anyway?

Most people, if they've heard of it at all, vaguely remember a news story involving an airport, a wiped phone, and some kind of hacker operating system. Indge says the real reason to use an alternative phone OS is much more ordinary. In an age when your TV might be watching you, it's not unreasonable to want a slice of your life back. And yes, he notes, the duress password feature does do what you've read about.

The basics: GrapheneOS is an open source, privacy and security focused version of Android. It's maintained by a Canadian nonprofit foundation, and it's built on the same Android Open Source Project code that Google itself uses. Developer Daniel Micay started it in 2014 as a one-man effort to harden Android. Today it has several full-time and part-time developers, funded by donations.

On the surface, you'd barely notice a difference. It's the same Android experience you already know. The changes are under the hood, in a hardened security layer. The key difference is how Google's own apps are handled. On stock Android, Google's apps and services are welded into the system with special privileges. On GrapheneOS, they're entirely optional. If you do install them, they run in a sandbox, like any other app, without that deep system access.

Indge frames the decision this way. The question isn't, why would I need this? It's, if not now, then when? Companies know that getting customers into their ecosystem early can keep them there for life.

Now, which phones can run it?

Right now, the only officially supported phones are Google's own Pixels, most models from the Pixel 6 onward, plus the Pixel Tablet. That's the irony Indge points out: an operating system that helps you de-Google your phone currently runs only on Google hardware.

That's starting to change. GrapheneOS announced a partnership with Motorola in March 2026, saying the two were collaborating on future devices that meet its privacy and security standards. At the end of September, Motorola said its upcoming flagship, the Motorola Signature 27, would support GrapheneOS, though the timeline is still unclear. Existing Motorola phones don't qualify.

There's also a catch for anyone eyeing Google's newest phone. GrapheneOS treats a hardware feature called memory tagging extension, or MTE, as non-negotiable for its security standards. The new Pixel 11 shipped without it. So, for now, the Pixel 11 is not supported. And because Google has removed some memory management features from the open source Android code, the GrapheneOS team has had to build hardware-specific workarounds for some devices.

Indge started out on a Pixel 9a and liked it so much that his Pixel 10 ran stock Android for only about ten minutes. Just long enough to turn it on, get through setup, and plug it into his PC to install GrapheneOS. What began as a curiosity became his preferred phone.

He says two seemingly contradictory things make it work for him. First, it doesn't feel like a version of Android. It just feels like Android. Hand it to any Android user and they'd know their way around. But second, dig a little deeper and there's a trove of fine-grained options and controls that stock Android simply doesn't have.

Let's talk about the compromises, because there are some.

The big one is tap-to-pay. If you like leaving home without a wallet, this may not be for you. Although, Indge notes, some people would rather carry a physical card than have Google or Samsung sitting in the middle of every transaction.

Then there's Android Auto. GrapheneOS fully supports it through its sandboxed Google Play setup, and Indge says it works most of the time, though it occasionally needs fiddling. His own case was extreme. He'd replaced his car's stereo with a cheap, no-name Android head unit, and it took him about a week to find the right combination of settings to get it talking to his phone. Having granular control over everything is great, he says, until you're three menus deep hunting for the right switch. With factory car systems it's been much easier. Aside from one Chevy rental where he had to dig out a spare USB cable, every car he's tried connected without trouble. And he admits he isn't sure whether his hiccups came from GrapheneOS or from Google's own occasionally buggy updates.

The camera is another trade-off. GrapheneOS's own camera app works and keeps improving, but Google's camera app still takes noticeably better pictures, since Google designs both the hardware and the software. The upside is that if you want Google's camera, you can just install it like any other app.

How about installing it?

GrapheneOS has a web installer that handles the tricky parts. It unlocks the bootloader, flashes the operating system, and re-locks the phone with new keys, all in one go. There's a command-line route too, but the web installer is far more approachable. One big warning: installing GrapheneOS wipes your phone completely, so back up anything important first.

Once it boots, you might think you're looking at stock Android. The most obvious difference is the app store. GrapheneOS has its own store with the project's own apps, like Camera, Messaging, and a PDF reader, along with optional sandboxed versions of the Google Play Store, Android Auto, and Google services. You can rebuild the Android you left behind, or make the phone entirely your own.

And since GrapheneOS doesn't impose Google's restrictions on sideloading or third-party stores, Indge has found plenty of alternatives. He uses the Aurora Store in place of the Play Store for everyday needs, and he browses F-Droid and the included Accrescent store for open source projects.

A few apps he's discovered along the way. FeedFlow, a simple RSS reader that he says rekindled his love of news feeds, something he's missed since Google killed Google Reader in 2013. IronFox, a hardened version of Firefox. DNSnet, which creates a local VPN on the phone to filter traffic and block malicious or unwanted sites. Vanadium, the hardened Chromium browser that comes built into GrapheneOS. FreeOTP, a no-frills authenticator app for six-digit login codes. And Organic Maps, an offline mapping app with no fees, no accounts, and no internet connection required once you've downloaded your area.

So, should you make the switch?

Indge encourages anyone curious to try it, but with realistic expectations. Our phones have become extensions of ourselves, so changing the software at their core can feel intimidating. Before you switch, check that the apps you depend on will still work. Most likely they will, but you don't want to find out weeks in that your bank's app won't cooperate when the credit card bill is due. Better yet, if you have an old Pixel lying around, install GrapheneOS on it first and try it around the house on Wi-Fi.

And he stresses that GrapheneOS isn't a hacker OS or a hobbyist ROM. It's just another flavor of Android. There's Google's stock version. There are manufacturer versions, like Samsung's, that push the company's own apps. And there's GrapheneOS, the security flavor. His analogy: it drives exactly like the car you already know, it just has better locks and fully tinted windows. If you want Google's full suite of apps, you can have it. If you'd rather use open source alternatives, you can do that too. You decide how locked down the phone should be, and you can grant or restrict permissions for Google's services just as you would for any other app.

That freedom, plus the team's uncompromising approach to security, is what keeps him from chasing the next shiny phone.

To sum up his verdict. The good: hardened security, an experience any Android user will feel at home in, sandboxed Google services that work as they should, and Motorola hardware on the way. The bad: Android Auto can be fussy, Google's own camera software is still better, tap-to-pay is off the table for now, and the Pixel 11 isn't supported yet.

That was "After 15 months with GrapheneOS, I won't go back to stock Android," by Nick Indge, from Ars Technica.
