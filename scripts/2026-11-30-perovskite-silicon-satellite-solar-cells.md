---
title: Perovskite-silicon satellite solar cells hit 29% efficiency in a space sunlight model
source_url: https://interestingengineering.com/energy/solar-cells-for-satellites-hit-29-efficiency
author: Mrigakshi Dixit, Interesting Engineering
date: 2026-11-30
---

Perovskite-silicon solar cells for satellites hit 29 percent efficiency in a space sunlight model. This story is from Interesting Engineering, written by Mrigakshi Dixit, and published on November 30th, 2026.

Here's the short version. Researchers have built a computer model that predicts how a cheap, lightweight kind of solar cell would actually perform in orbit, before anyone launches one. And it tells satellite designers which chemical recipe and which layer thickness to pick for a specific orbit.

Let's start with the problem. Solar panels built for rooftops sit still. Satellites don't. An orbiting spacecraft is constantly twisting relative to the sun, so the angle of the incoming light keeps changing. On top of that, satellites go through extreme swings in temperature, and they take unfiltered radiation that no atmosphere is softening. Standard laboratory tests don't really capture any of that.

So a research team led by Yonsei University in South Korea built a new optical and thermal simulation framework to close that gap. They worked with collaborators from Sandia National Laboratories and the University at Buffalo. The goal was to optimize something called a perovskite-silicon tandem solar cell for particular satellite orbits, long before a single panel leaves the ground.

In the team's own words from the study paper, quote, "This work provides design guidelines for tailoring tandem solar cells to achieve the highest power generation while accounting for satellite motion." End quote.

Now, some background on why this matters. Today, satellites are usually equipped with what are called multi-junction three-five solar cells. Those are built from compound semiconductors. They deliver high efficiency and they resist radiation well, but they are expensive to make.

Perovskite-silicon tandems are the challenger. A tandem stacks a thin perovskite layer on top of a silicon cell, so the two layers can share the work of capturing sunlight. The article describes them as lightweight, radiation-tolerant, and far cheaper, which makes them attractive for the big commercial satellite constellations that need lots of panels.

On Earth, perovskite cells have already passed 34 percent efficiency, and they offer high power density at low cost. But there's a catch. In a tandem, the top and bottom layers have to produce matching amounts of electrical current, and that balance is delicate. In orbit, shifting sunlight angles and extreme temperatures could easily knock that current balance out of whack. And the usual models miss these space conditions, because they're often built around sunlight as it arrives at the Earth's surface, not sunlight in space.

So here's what the Yonsei-led team did differently. They used the space solar spectrum, known as Air Mass Zero, which is sunlight with no atmosphere filtering it. They paired that with optics that account for the angle the light hits the cell, and with a thermal model that follows how the cell's temperature changes over the course of an orbit.

Using the simulation software COMSOL Multiphysics, the researchers modeled how light travels through the perovskite layer and down into the textured silicon base underneath, at angles from straight on, zero degrees, all the way out to 80 degrees.

The thermal model covered temperatures from minus 100 degrees Celsius up to plus 100 degrees Celsius. It factored in single-axis solar tracking, direct sunlight, sunlight reflected off the Earth, the Earth's own infrared heat, and the cell radiating its heat away into deep space.

Next, the materials. The team evaluated four perovskite compositions. Each has a slightly different bandgap, which is basically how much energy the material needs from light to free up an electron. The range ran from 1.52 to 1.67 electron volts. The four were methylammonium lead iodide, formamidinium lead iodide, and two mixed formulas of formamidinium and cesium with bromide added, one with 17 percent bromide and one with 24 percent.

And they tested these against three real satellite orbits. First, Starlink-33674, in low Earth orbit. Second, Iridium-181, in a near-polar low Earth orbit. And third, Galileo-31, in medium Earth orbit.

So what did they find?

The 24 percent bromide perovskite, the one with the highest bandgap at 1.67 electron volts, produced the highest average current across all three orbits. It also held near-peak output across a wide range of layer thicknesses, about a 1,000-nanometer window. That kind of tolerance matters, because real manufacturing never hits an exact thickness every time.

Under direct space sunlight, the two bromide formulas reached projected efficiencies of 29.00 percent and 28.23 percent. That beat the pure iodide cells, which landed in a range of 26.63 to 27.11 percent.

The broader lesson is that a higher perovskite bandgap boosts the matched current, the voltage, and the projected efficiency in space. But there's a trade-off. That wider thickness tolerance comes with a need for a thicker absorber layer once you account for the real heat loads in orbit.

The team put it this way, quote, "The simulation results reveal that a higher perovskite bandgap increases the matched photocurrent, voltage, and projected efficiency under AM0 illumination. The broader thickness tolerance for current matching comes at the expense of a larger optimal absorber thickness under on-orbit thermal conditions." End quote.

It's worth being clear about what this is and isn't. These are simulation results. Nobody flew these cells in this study. The 29 percent figure is a projected efficiency from the model, not a measured result from a panel in orbit.

But that's the point of the work. Building and launching hardware is slow and expensive. A model that captures orbital motion, the real space spectrum, and orbital temperature swings lets engineers narrow down the best design on the ground first.

The key takeaways from the article: the new model predicts how affordable, lightweight perovskite-silicon solar cells will perform in space before they're ever launched. The researchers identified the best chemical recipes and layer thicknesses for specific satellite paths. And satellite engineers now have a roadmap for customizing solar cell design to a specific mission's orbit, right here on the ground.

That's the story, from Interesting Engineering.
