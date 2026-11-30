---
title: Two experiments extend qubit lifetime without repeated error syndrome measurements
source_url: https://phys.org/news/2026-11-qubit-lifetime-error-syndrome.html
author: Ingrid Fadelli, Phys.org
date: 2026-11-29
---

Two experiments extend qubit lifetime without repeated error syndrome measurements. From Phys.org, by Ingrid Fadelli.

Quantum technologies, meaning machines that store, process, or collect information using the rules of quantum mechanics, may one day beat ordinary computers and sensors at certain jobs. But there's a catch. The delicate quantum states they rely on are easily disturbed by their surroundings, and those disturbances cause errors.

To deal with that, scientists have been developing quantum error correction. The idea is to spread information across a carefully arranged quantum state called a logical qubit, which is built so that some errors can be reversed.

Most error correction schemes work the same basic way. The system repeatedly takes measurements to look for signs of an error, called error syndromes. Then it uses those measurements to decide what fix to apply. Some of these approaches have done well. But the measurements themselves are imperfect, and the delays involved in measuring and then reacting can introduce problems of their own.

Now, two independent teams, writing in the journal Nature Physics, have demonstrated a different approach. It's called autonomous quantum error correction. One team was based at Tsinghua University and partner institutions. The other was based at the International Quantum Academy and its partners. Both groups managed to restore a protected quantum state without repeatedly measuring error syndromes, and in doing so, both extended the lifetime of their qubits.

Weizhou Cai, a researcher at the University of Science and Technology of China and a co-author of the first paper, explained where the idea came from. His group had previously worked on simulating quantum channels and carrying out arbitrary quantum operations. Quantum channels, he said, are the general mathematical framework for describing any physically realizable quantum process, and that includes error correction. And importantly, some ways of implementing these channels don't require measurements or real-time feedback at all.

So the team set out to reproduce the error correction process using controlled interactions with auxiliary qubits. Put simply, they used helper qubits to carry error-related information away, restoring the stored quantum information without ever measuring what went wrong.

The goal was ambitious. They didn't just want to show that the technique worked. They wanted to show that it protected information well enough to outweigh the new errors that the correction operations themselves introduce. In Cai's words, they aimed to surpass the break-even point, where the corrected logical qubit holds onto quantum information longer than the best uncorrected physical qubit. Achieving that, he said, would directly answer their original question.

Here's how the experiment worked. The researchers stored quantum information in microwave photons trapped inside a superconducting cavity. If a photon escaped, it would disturb the stored state. So they ran error correction over and over to restore the state, without measuring which error had occurred.

Cai stressed that the point was not to stop photons from leaking out. Photons still escape naturally. Instead, the encoding they used lets the quantum information be recovered even after a photon has been lost. The goal was to extend the life of the information, not the photons.

There's a subtle problem, though. When you don't know whether a photon has escaped, the stored quantum state becomes more uncertain. Physicists describe that uncertainty with a quantity called entropy, which is essentially a measure of how mixed or random a state is. Autonomous error correction tackles this by moving that error-related entropy onto a helper qubit, called an ancilla. The ancilla can then be reset, which throws the entropy away. That lets the encoded state be restored without measuring the error or applying measurement-based feedback.

But resetting a helper qubit that's directly connected to the storage cavity creates its own trouble. The helper releases energy at unpredictable moments, and its interaction with the cavity can introduce fresh errors.

Cai said a key innovation in their work was adding a second ancilla qubit, one that is not directly coupled to the storage cavity. The entropy gets passed along to this more distant helper, and that's the one they reset. This removes the error-related entropy while keeping the noise of the reset process away from the stored information.

The result is a design that repeatedly corrects errors using carefully controlled microwave signals, combined with engineered dissipation, a deliberate way of letting unwanted energy drain out. Its biggest advantage is that it never has to measure errors and decide on a fix during each correction cycle. Coherent microwave drives and engineered dissipation do all the work.

And it passed the test. The protected logical qubit kept its quantum information about 4 percent longer than the best uncorrected physical qubit in their system. That's a modest margin, but it puts them past the break-even point.

The second team, at the International Quantum Academy, developed a similar approach. They also stored a logical qubit in microwave photons in a superconducting cavity, restored the logical state after photon loss, and transferred the error information to a helper qubit that was then reset.

The main difference is in how the helper qubits were used. Cai's group passed error information through two helper qubits and reset the more distant one. The International Quantum Academy team used just one helper qubit, and reset it through a deliberately leaky resonator. That's a device that can briefly hold microwave energy but is designed to let it escape quickly into the surroundings, acting as an outlet for unwanted energy.

This team compared how long quantum information survived in three cases: with their correction, without correction, and in the best physical qubit encoding available on their device. With correction, the logical qubit's lifetime stretched to about 2 milliseconds. That's 18 percent longer than the best physical qubit in the same system.

They went a step further, too. In a separate experiment, they applied the protocol to quantum sensing, testing whether it could improve the measurement of a tiny frequency shift. Taken together, their results point to uses in both quantum information storage and quantum sensing.

So what does this all add up to? Both studies are experimental demonstrations that autonomous error correction can push a logical qubit's lifetime beyond that of the best physical qubit in the same device. That hints at a path toward more reliable quantum computers, memories, and sensors.

Cai highlighted why skipping the measurements matters. Without repeated error syndrome measurements and real-time feedback, the demands on external control hardware drop considerably. You no longer need fast real-time feedback electronics, such as field-programmable gate arrays, or repeated so-called quantum non-demolition measurements.

Because these protocols don't need to measure and plan corrections on the fly, they may be easier to scale up than measurement-based approaches. In other words, they could make it easier to protect many logical qubits at once.

Cai also noted that because their scheme is built on quantum channel simulation, the method isn't, in principle, tied to the specific encoding used in this experiment. It could be extended to other encodings of this type, and potentially adapted to other quantum computing platforms. He thinks it could be especially useful in systems where measurements are slow, where measurements are error-prone, or where fast real-time feedback is hard to implement.

Looking ahead, Cai's group plans to work in two main directions. The first is reducing errors introduced by the helper qubit during recovery. Their current approach needs joint quantum operations between the storage cavity and a helper qubit, and if that helper loses energy in the middle of an operation, it can corrupt the stored information. So they want control methods that are more resilient to those helper-qubit errors.

The second direction is handling bigger losses. Right now, the recovery step can't fix cases where two or more photons are lost within a single correction cycle. With more precise control, the team hopes to design additional recovery operations and build them into each cycle, so the system can correct multiple-photon losses and perform even better.

If those improvements pan out, they could further extend the lifetime of quantum memories, and help pave the way toward larger and more reliable quantum computers.

That was "Two experiments extend qubit lifetime without repeated error syndrome measurements," by Ingrid Fadelli, from Phys.org. The studies are by Lida Sun and colleagues, and Zhongchu Ni and colleagues, both published in Nature Physics.
