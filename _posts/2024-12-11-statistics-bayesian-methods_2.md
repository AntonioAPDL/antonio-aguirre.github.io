---
layout: post
published: true
title: "Monte Carlo error in a flood warning probability"
date: 2024-10-11
updated: 2026-12-15
last_modified_at: 2026-12-15
theme: Bayesian workflow
tags: [bayesian-statistics, computation, diagnostics]
series: "Bayesian workflow"
series_order: 2
description: "For an exceedance probability near 0.01, an effective sample size of 1,000 for the indicator gives a Monte Carlo standard error of about 0.003."
excerpt: "How precisely can a simulation distinguish a one-in-fifty chance of flooding from a one-in-a-hundred chance?"
math: true
---

A simulation may estimate tomorrow’s average gauge reading to three decimal places and still leave considerable doubt about whether the chance of crossing a warning level is one in fifty or one in a hundred.

For each predictive draw, an indicator records a one if the reading exceeds the threshold and a zero otherwise. Its average estimates the probability. The effective sample size for this estimate comes from the sequence of zeros and ones.

## Checks before sampling
{: #prepare-the-model-for-computation}

Parameterization affects posterior geometry and numerical stability. Centered and noncentered forms can produce different computational behavior in hierarchical models. Scale parameters spanning several orders of magnitude may require rescaling or transformation. For constrained parameters, the transformation must preserve support and allow stable evaluation of the density and its derivatives.

Several checks are inexpensive before the first full fit.

- Can the log density be evaluated at reasonable parameter values?
- Do simulated data have the expected dimensions and units?
- Do transformed parameters remain finite under plausible inputs?
- Are constraints handled by the parameterization rather than by fragile penalties?
- Does a small artificial dataset produce interpretable output?

A divergent transition can arise from an incorrect transformation or from the geometry of the intended posterior. Comparing the transformed density with a hand calculation at a few known inputs can narrow the search before any change to the sampler.

## A Gaussian tail probability as a reference
{: #fit-in-stages}

With a known initial level and fixed variances, tomorrow’s gauge reading has a Gaussian distribution. A normal tail area therefore provides an independent check on the simulated probability. At a threshold below the mean, the answer must exceed one half. A routine that returns the lower tail will fail this check.

The next fit allows the current level to be uncertain. A third fit estimates the variances as well. A discrepancy that first appears in the third calculation narrows the search considerably. For a first fit to observed data, a short record spanning a rise and a fall tests both directions of the state update.

Saving the inputs and the exact tail area gives a permanent test case. A faster implementation can then be checked even if the original simulation code has changed.

## Mixing of the exceedance indicator
{: #mcmc-diagnostics}

When possible, Markov chain Monte Carlo runs should begin at dispersed values. Trace plots, rank plots and split $$\hat R$$ help detect differences between chains. For Hamiltonian Monte Carlo, divergences, tree depth and energy diagnostics can reveal difficulties in exploration. The indicator sequence deserves a separate look. Two chains can spend similar amounts of time near the posterior mode while only one visits the states associated with a flood.

For a stationary run with a suitable central limit theorem, an estimate of the Monte Carlo standard error is

$$
\sqrt{\widehat p(1-\widehat p)/N_{\rm eff}},
$$

where the effective sample size is for the indicator. With a probability near 0.01 and 1,000 effectively independent draws, that error is about 0.003. It is large compared with the probability. If the run contains no exceedances, substituting zero in this formula gives an especially misleading impression of precision.

Sometimes the conditional distribution of tomorrow’s reading is available given the state and the parameters. Averaging the conditional tail areas then avoids simulating a fresh reading at each iteration. The Monte Carlo error calculation uses this new sequence of probabilities.

Additional iterations can reduce Monte Carlo error when chains explore the relevant posterior regions. They do not ensure movement between separated modes or correct an invalid transformation. Persistent mixing problems require examination of the parameterization, prior assumptions, and sampling algorithm before a longer run is justified.

## Checking a posterior approximation
{: #approximate-inference-diagnostics}

A variational fit may converge to nearly the same objective value from several initializations while understating uncertainty in the river level. A Laplace approximation can reproduce the location of a peak and miss the shape of the upper tail.

For a short series, compare the approximation with a slower reference fit. Repeat the comparison under several initializations and on simulated records for which the river crossed the warning level. Report any change in the forecast probability alongside its uncertainty under the fitted model.

With known variances, the filtering distribution of the current level is Gaussian. Comparing its moments with the approximate moments is a first check. Passing both distributions through the exceedance calculation can reveal a consequential tail error even when the variance estimates appear close.

## The run record
{: #record-the-run}

Record the data version, code commit, random seeds, package versions, hardware or cluster environment, model configuration, and output paths when launching a run. For long jobs, retain logs that distinguish failures in model code from resource limits, missing files, and external services. These records should be written with the results, before the computing environment changes.

For example, a late correction to yesterday’s reading can alter the warning probability even with identical code and seeds. Saving the input snapshot makes that change traceable.

## When to extend the run
{: #practical-stopping-rule-for-computation}

If independent runs disagree in the last digit of a reported probability, fewer digits may suffice. If two runs lead to different warnings, check whether both chains explored the upper tail before increasing the run length. Additional iterations help once the chains explore the relevant distribution and the remaining error is Monte Carlo variation.

## References

- Vehtari, A., Gelman, A., Simpson, D., Carpenter, B., and Buerkner, P. "Rank-normalization, folding, and localization: An improved $$\hat R$$ for assessing convergence of MCMC." [Bayesian Analysis](https://projecteuclid.org/journals/bayesian-analysis/volume-16/issue-2/Rank-Normalization-Folding-and-Localization--An-Improved-R%cb%86-for/10.1214/20-BA1221.full).
- Stan Development Team. [Stan Reference Manual: MCMC diagnostics](https://mc-stan.org/docs/reference-manual/analysis.html).
