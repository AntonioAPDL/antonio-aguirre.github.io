---
layout: post
published: true
title: "Forecasting the river level and the gauge reading"
date: 2024-09-29
updated: 2026-12-15
last_modified_at: 2026-12-15
theme: Bayesian workflow
tags: [bayesian-statistics, workflow, modeling]
series: "Bayesian workflow"
series_order: 1
description: "Measurement error adds to the variance of tomorrow’s reading. The two forecasts have the same mean."
excerpt: "A bridge engineer needs the height of the river. A forecast scored against the gauge has to allow for instrument noise."
math: true
---

A river gauge records the water level once a day. On the evening before a storm, a forecaster and a bridge engineer consult the same record.

The forecaster will check tomorrow’s forecast against the published reading. The engineer needs to know how high the water will rise relative to the bridge. An instrument can register a rise even when the river stays level.

A single model can provide both forecasts. The difference between them appears in the last step of a simulation.

## River level and measurement error
{: #from-data-to-assumptions}

Over a few days, two sources of variation may account for much of the movement in the record. The river rises and falls between visits. Each visit also introduces a measurement error. Repeated measurements taken a few seconds apart would help estimate the second source, but the archive contains only one reading per day.

Call the water level $$X_t$$ and the reading $$Y_t$$. As a first approximation over a short period, suppose

$$
X_t=X_{t-1}+\eta_t,\qquad Y_t=X_t+\epsilon_t.
$$

Let the initial level have a normal distribution centered at a plausible height for this site. Take the daily changes and measurement errors to be independent, centered normal variables with respective variances $$q$$ and $$r$$, independent over time and of the initial level. For the moment, suppose both variances are known.

Suppose the current level, given the readings so far, has variance $$P_t$$. Tomorrow’s level has variance $$P_t+q$$. Tomorrow’s reading has variance $$P_t+q+r$$. The two forecasts have the same mean. A comparison of means alone would miss the difference in the probability of crossing a warning threshold.

## A drifting gauge or a persistent rise?
{: #model-modules}

A gauge that starts drifting calls the measurement equation into question. A rise that persists for several days after a storm casts doubt on the independent daily increments in the first equation. Both can produce a sequence of positive forecast errors.

A nearby gauge may help distinguish these explanations. A rise at both sites, separated by a plausible travel time, is difficult to attribute to a fault in one instrument. If both gauges underwent recalibration on the same day, the maintenance records become especially relevant.

Two sites can use identical instruments even though the river responds quite differently to rainfall at each location. A calibration study upstream might inform the measurement variance downstream. Transferring the variance of daily changes would require a hydrological argument as well.

## Priors for overnight changes
{: #priors-as-predictive-statements}

How far could the river plausibly rise overnight? A hydrologist may find this question considerably easier to answer than a question about the upper tail of a prior for $$q$$. In the Gaussian model, roughly 95% of daily changes fall within $$2\sqrt{q}$$ of zero for fixed $$q$$. This calculation gives the prior a scale in units of water level.

For each draw of the variances from their prior, simulate a week of levels and add the measurement errors. A plausible sequence of levels accompanied by implausibly erratic readings points to the prior on instrument precision.

After seven independent daily increments the variance of the change from the starting level is $$7q$$, conditional on $$q$$. A prior that gives plausible one-day forecasts can put far too much probability on a river that wanders out of any reasonable range over a season.

## What consecutive readings reveal
{: #a-first-complete-model}

A change in consecutive readings contains the change in water level and the difference of two measurement errors. Conditional on fixed $$q$$ and $$r$$, its variance is $$q+2r$$. A noisy series of changes could therefore come from a very responsive river or from an imprecise instrument.

Consecutive changes share one error with opposite signs. Their covariance is $$-r$$ under these assumptions. A simulation can check this covariance as well as the variance of the changes. If the instrument errors persist or the river has momentum, the interpretation of that covariance changes.

The two calculations also expose a limitation of the random walk. Its daily changes can reproduce the short-term variation in the record even as the uncertainty in the level grows without bound. Nothing brings the river back toward a typical seasonal height.

## Before fitting the gauge model
{: #pre-fit-checklist}

A forecast of a warning-level reading can be specified before the first fit.

- Issue the probability of a reading above the warning level tomorrow, using measurements available by this evening. Record the gauge, units, issue time and treatment of missing days.
- State the independence assumptions and the prior ranges for an overnight change and a measurement error. Check them against short sequences of simulated readings.
- Save a two-day example with known variances. Check the variance of the increment and the covariance of consecutive increments on longer simulations.
- Report the estimated exceedance probability and its numerical uncertainty. Examine runs of missed warnings before relying on the forecast during a storm.

For the bridge engineer, a simulated path ends with tomorrow’s water level. For the published reading, the simulation continues for one more draw, the error made by the instrument tomorrow.

## References

- Gelman, A., Vehtari, A., Simpson, D., et al. "Bayesian workflow." [arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Gelman, A., Carlin, J., Stern, H., Dunson, D., Vehtari, A., and Rubin, D. [Bayesian Data Analysis](http://www.stat.columbia.edu/~gelman/book/).
