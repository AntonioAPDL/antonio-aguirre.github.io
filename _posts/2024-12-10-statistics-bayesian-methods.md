---
layout: post
published: true
title: "From questions to a generative model"
date: 2024-09-29
updated: 2026-12-14
last_modified_at: 2026-12-14
theme: Bayesian workflow
tags: [bayesian-statistics, workflow, modeling]
series: "Bayesian workflow"
series_order: 1
description: "A daily river gauge gives two plausible targets for tomorrow’s forecast. The difference is a measurement error."
excerpt: "Should tomorrow’s forecast include the noise in tomorrow’s measurement?"
math: true
---

Suppose a gauge reports the river level once a day. Tomorrow I’ll see a number on the gauge. Is that number what I want to predict, or do I want the water level that gave rise to it?

If I’m checking a forecast against tomorrow’s published reading, I want the first quantity. If I’m deciding whether water will reach a particular height, I care about the second. I could fit exactly the same model in both cases and still need two different predictive distributions.

I’ll use this hypothetical gauge throughout these six notes. The distinction between a reading and a level seems small until we start checking forecasts against observations.

## From data to assumptions

A generative model describes how observations could arise under specified assumptions. It need not reproduce the physical process in every detail. It must specify the distributions and dependencies needed to simulate observations, examine prior and posterior predictive behavior, and assess discrepancies relevant to the analysis target.

Call the water level $$X_t$$ and the reading $$Y_t$$. As a first approximation over a short period, suppose

$$
X_t=X_{t-1}+\eta_t,\qquad Y_t=X_t+\epsilon_t.
$$

Let the initial level have a normal distribution centered at a plausible height for this site. Take the daily changes and measurement errors to be independent, centered normal variables with respective variances $$q$$ and $$r$$, independent over time and of the initial level. For now imagine that we know those variances.

Suppose the current level, given the readings so far, has variance $$P_t$$. Tomorrow’s level has variance $$P_t+q$$. Tomorrow’s reading has variance $$P_t+q+r$$. The two forecasts have the same mean. I could check their means indefinitely and miss the difference that matters for a warning threshold.

## Model modules

The two equations also tell me where to look when something goes wrong. A gauge that starts drifting calls the second equation into question. A rise that persists for several days after a storm makes me reconsider the independent daily changes in the first. Either can produce a sequence of positive forecast errors.

A nearby gauge might help me distinguish the two explanations. If the rise appears at both sites at plausible travel times, a fault in a single instrument becomes a less convincing explanation. If both instruments were recalibrated on the same day, I’d want the maintenance records as well.

The same question comes up when borrowing a model fitted upstream. I might be happy to reuse the description of the measuring instrument and quite unwilling to reuse a model of how the river responds to rainfall.

## Priors as predictive statements

How far could the river plausibly rise overnight at this site? I find that question easier to answer than one about the upper tail of a prior for $$q$$. For a given value of $$q$$, roughly 95% of the daily changes in my Gaussian model fall within $$2\sqrt{q}$$ of zero. That gives me a way to recognize an implausible scale.

Now I’d draw the variance from its prior, simulate a week and plot the levels. I’d repeat the exercise with measurement error added. If a plausible looking river produces a record full of implausible jumps, I’d take another look at the prior on instrument precision.

The length of the simulation matters. After seven independent daily increments the variance of the change from the starting level is $$7q$$, conditional on $$q$$. A prior I like for tomorrow can put far too much probability on a river that wanders out of any reasonable range over a season.

## A first complete model

The small model is already rich enough to expose a difficulty. A change in consecutive readings contains the change in water level and the difference of two measurement errors. Conditional on fixed $$q$$ and $$r$$, its variance is $$q+2r$$. A noisy series of changes could therefore come from a very responsive river or from an imprecise instrument.

Consecutive changes share one error with opposite signs. Their covariance is $$-r$$ under these assumptions. That gives me a second quantity to examine in a simulation. If the instrument errors persist or the river has momentum, the interpretation of that covariance changes.

I’d start with this model because I can check those calculations by hand. I would be reluctant to extrapolate the random walk across seasons. It has no mechanism to bring the level back toward a typical height.

## Pre-fit checklist

Before fitting, I try to make the following items explicit:

1. The target quantity and the future or population setting.
2. The observed data, transformations, exclusions, and missingness rules.
3. The modular generative assumptions.
4. The priors or regularization choices on observable scales.
5. The smallest data example that should run correctly.
6. The posterior or predictive summaries that will be reported.
7. The first checks that would make the model unacceptable.

For tomorrow’s reported reading I need one more draw after simulating the level. I add tomorrow’s measurement error. In the next note I’ll ask how precisely the computation estimates the probability of crossing a warning threshold.

## References

- Gelman, A., Vehtari, A., Simpson, D., et al. "Bayesian workflow." [arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Gelman, A., Carlin, J., Stern, H., Dunson, D., Vehtari, A., and Rubin, D. [Bayesian Data Analysis](http://www.stat.columbia.edu/~gelman/book/).
