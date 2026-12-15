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

A river gauge records the water level once a day. A forecast for tomorrow might refer to the number that will appear on the gauge or to the height of the water at the site. How much difference can that distinction make?

The distinction matters whenever the instrument is noisy. A forecaster whose predictions are checked against the published record needs a distribution for the next reading. An engineer concerned about water reaching a bridge needs a distribution for the level itself. The same fitted model can supply both.

This hypothetical gauge will recur throughout the six notes on Bayesian workflow. It offers a simple way to follow a modeling choice from the observation equation to the evaluation of a forecast.

## From data to assumptions

A generative model describes how observations could arise under specified assumptions. It need not reproduce the physical process in every detail. It must specify the distributions and dependencies needed to simulate observations, examine prior and posterior predictive behavior, and assess discrepancies relevant to the analysis target.

Call the water level $$X_t$$ and the reading $$Y_t$$. As a first approximation over a short period, suppose

$$
X_t=X_{t-1}+\eta_t,\qquad Y_t=X_t+\epsilon_t.
$$

Let the initial level have a normal distribution centered at a plausible height for this site. Take the daily changes and measurement errors to be independent, centered normal variables with respective variances $$q$$ and $$r$$, independent over time and of the initial level. For the moment, suppose both variances are known.

Suppose the current level, given the readings so far, has variance $$P_t$$. Tomorrow’s level has variance $$P_t+q$$. Tomorrow’s reading has variance $$P_t+q+r$$. The two forecasts have the same mean. A comparison of means alone would miss the difference in the probability of crossing a warning threshold.

## Model modules

A gauge that starts drifting calls the measurement equation into question. A rise that persists for several days after a storm casts doubt on the independent daily increments in the first equation. Both can produce a sequence of positive forecast errors.

A nearby gauge may help distinguish these explanations. A rise at both sites, separated by a plausible travel time, is difficult to attribute to a fault in one instrument. If both gauges underwent recalibration on the same day, the maintenance records become especially relevant.

The distinction also matters when transferring a model from an upstream site. The two sites may use identical instruments even though the river responds quite differently to rainfall at each location.

## Priors as predictive statements

How far could the river plausibly rise overnight? A hydrologist may find this question considerably easier to answer than a question about the upper tail of a prior for $$q$$. In the Gaussian model, roughly 95% of daily changes fall within $$2\sqrt{q}$$ of zero for fixed $$q$$. This calculation gives the prior a scale in units of water level.

A useful prior predictive exercise draws the variance, simulates a week of levels, then adds the measurement errors. A plausible sequence of levels accompanied by implausibly erratic readings points to the prior on instrument precision.

The length of the simulation matters. After seven independent daily increments the variance of the change from the starting level is $$7q$$, conditional on $$q$$. A prior that gives plausible one-day forecasts can put far too much probability on a river that wanders out of any reasonable range over a season.

## A first complete model

The small model is already rich enough to expose a difficulty. A change in consecutive readings contains the change in water level and the difference of two measurement errors. Conditional on fixed $$q$$ and $$r$$, its variance is $$q+2r$$. A noisy series of changes could therefore come from a very responsive river or from an imprecise instrument.

Consecutive changes share one error with opposite signs. Their covariance is $$-r$$ under these assumptions. A simulation can check this covariance as well as the variance of the changes. If the instrument errors persist or the river has momentum, the interpretation of that covariance changes.

The model is a useful starting point precisely because both calculations are available by hand. Its limitations become apparent over longer periods. Nothing in the random walk brings the river back toward a typical seasonal level.

## Pre-fit checklist

A short description of the proposed analysis can settle several questions before fitting begins.

1. The target quantity and the future or population setting.
2. The observed data, transformations, exclusions, and missingness rules.
3. The modular generative assumptions.
4. The priors or regularization choices on observable scales.
5. The smallest data example that should run correctly.
6. The posterior or predictive summaries that will be reported.
7. The first checks that would make the model unacceptable.

For tomorrow’s reported reading, the simulation requires one additional draw after generating the water level. That draw represents tomorrow’s measurement error. How precisely can the resulting simulation estimate the probability of crossing a warning threshold?

## References

- Gelman, A., Vehtari, A., Simpson, D., et al. "Bayesian workflow." [arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Gelman, A., Carlin, J., Stern, H., Dunson, D., Vehtari, A., and Rubin, D. [Bayesian Data Analysis](http://www.stat.columbia.edu/~gelman/book/).
