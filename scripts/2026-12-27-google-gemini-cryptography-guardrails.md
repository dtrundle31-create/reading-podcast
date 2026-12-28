---
title: "Google says it's adding guardrails to prevent Gemini from weakening cryptography"
source_url: https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/
site: TechCrunch
author: Anthony Ha, TechCrunch
date: 2026-12-27
---

Google says it's adding guardrails to prevent Gemini from weakening cryptography. This story comes from TechCrunch, by weekend editor Anthony Ha, published December 27th, with added detail from Google DeepMind's own announcement.

Here's the headline. Google says it is taking steps to stop its latest Gemini AI models from being used to, in the company's words, "break widely used cryptographic schemes." It's the newest chapter in a story that has been building all month, about whether artificial intelligence is starting to threaten the math that keeps the internet secure.

To understand why Google is doing this now, it helps to rewind a few weeks.

On December 2nd, the National Security Agency, the Cybersecurity and Infrastructure Security Agency, and the Office of the National Cyber Director put out an advisory urging organizations to speed up their move to post-quantum encryption. TechCrunch describes that statement as vaguely worded. It suggested that evolving threats require tech companies to work with the government to "expeditiously upgrade our digital infrastructure and cybersecurity capabilities."

That same day, nine of the biggest names in tech put out a joint statement of their own. Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI, and Oracle said they strongly support the government's guidance urging organizations to move to the post-quantum cryptography standards from the National Institute of Standards and Technology, and to accelerate that migration as soon as possible. They said they're working to help organizations and governments put that change in place across the internet.

That was a short statement, but it landed with a lot of weight. Confusion and speculation about how serious the threat really was led to a major selloff in bitcoin and other cryptocurrencies, which, of course, depend heavily on cryptography.

So where did the worry come from? According to TechCrunch, the source appeared to be research by Anthropic and OpenAI. Those companies said they had discovered "weaknesses in some of the cryptography that protects the internet." At the same time, they said those weaknesses "aren't an immediate threat to the public." So, a real finding, but one the companies said was not an emergency for ordinary people today.

Now to Google's move.

In a post on the Google DeepMind blog titled "Dedicated cryptanalysis safeguards for Gemini," Google laid out its reasoning. It opens by noting that modern cryptography underpins the security of the internet, protecting everything from private messages and financial systems to software updates and cloud infrastructure. Then it makes a striking admission. Google writes that recent progress in cryptanalysis, which is the field that studies attacks on encryption, shows that some widespread cryptographic schemes are not as secure as previously thought against an attacker using AI or a quantum computer. And it says, quote, "the use of AI in cryptanalysis is rapidly accelerating the risk of breaking widely used cryptography."

That's a notable thing for one of the world's biggest AI developers to say about its own field.

Google says the new guardrails come after, quote, "extensive discussions with defenders and engagement with the U.S. government." There are two parts to what it's doing.

The first part is a policy change. Google says it will update its Generative AI Prohibited Use Policy to make it, quote, "even more explicit that using our models to reduce the security of widely used cryptography is prohibited." Google frames this as consistent with restrictions it already has on things like cyberattacks and chemical, biological, radiological, or nuclear misuse. In other words, it is putting cryptography-breaking in the same bucket of dangerous uses.

The second part is technical, and that's the bigger deal. Google says it has started rolling out safeguards on its latest Gemini models, currently the models called Carbon and Neon. Those safeguards are meant to stop Gemini from being used to do three things. One: "break widely used cryptographic schemes." Two: "weaken hardness assumptions underlying cryptography." And three: "reduce the gap between computational complexity classes in ways that impact cryptography."

That last one is worth a moment. A lot of encryption rests on the assumption that certain math problems are simply too hard to solve in any reasonable amount of time. Those "hardness assumptions" are the foundation. If an AI could help chip away at them, or help close the gap between problems we think are hard and problems we know are easy, that could undermine encryption at a very deep level. So Google is not just blocking requests like "crack this password." It's trying to block help with the underlying math research that could weaken encryption broadly.

TechCrunch points out that this is a fraught kind of decision for AI companies. Restricting what a model can do in the name of safety tends to draw criticism. Anthropic, for example, was widely criticized after it announced new restrictions on how its Claude models can be used for AI research. And according to TechCrunch, social media commenters were already suggesting that Google is heading down a similar path.

Google seems to have anticipated that pushback, and much of its announcement is about what will not change.

The company says, quote, "We know how important it is for developers and researchers to have uninterrupted access to Gemini. That's why we've taken great care to minimize the impact of our new safeguards on defensive security, education, and other parts of science." Google says it expects the guardrails to affect only "a limited number of very specific requests."

It gives concrete examples. Security defenders can still use Gemini to port their code to post-quantum cryptography, which is exactly the migration the government and the industry are pushing for, and to secure their software using cryptographic libraries. Beyond cryptography itself, Google says people can keep securing their software and systems much as before, for example by doing security reviews, rewriting parts of a system to make it stronger, or running defensive security operations.

On the academic side, Google says Gemini will continue to support educational, textbook-style study of cryptography and of cryptanalysis algorithms. It also says Gemini will keep helping generate and check mathematical proofs, pointing to its work formally verifying the Signal messaging protocol with a tool called AlphaProof Code, along with broader math and science questions.

Google is also candid that the system won't be perfect. It acknowledges that AI guardrails for what it calls dual-use work, meaning work that can be used for both defense and attack, can occasionally produce "unnecessary refusals." In other words, Gemini may sometimes say no to a legitimate request. Google says it is continuously refining the safeguards to reduce those false positives.

The company closes by saying it will keep working with cyber defenders, including through a program it calls Fairwind, to promote strong defenses against cyber threats and, as Google puts it, raise the level of cybersecurity for everyone.

So, what's the bigger picture here?

First, this is a sign of how seriously the AI industry and the U.S. government are taking the idea that AI could make encryption easier to break. A month ago, that might have sounded like science fiction. Now there's a federal advisory, a joint statement from nine major tech companies, a crypto market selloff, and a major AI lab building specific blocks into its models.

Second, it shows the balancing act these companies face. Google wants to keep Gemini useful for the huge number of people who do legitimate security and math work, while making sure it can't become a shortcut for someone trying to weaken the protections the whole internet depends on. Where that line falls, and how often the model gets it wrong, is something developers and researchers will be watching closely.

And third, the practical takeaway is the same one the government and industry have been stressing all month: the move to post-quantum cryptography is no longer a someday project. Google's own message is that defenders should keep using tools like Gemini to make that transition happen, even as the company locks down the ways the same tools could be used to attack.

That's the story from TechCrunch, with additional detail from Google DeepMind's announcement.
