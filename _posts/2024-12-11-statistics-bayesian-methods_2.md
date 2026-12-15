---
layout: post
published: true
title: "Preparing and monitoring computation"
date: 2024-10-11
updated: 2026-12-14
last_modified_at: 2026-12-14
theme: Bayesian workflow
tags: [bayesian-statistics, computation, diagnostics]
series: "Bayesian workflow"
series_order: 2
description: "Monte Carlo error in an exceedance probability can be easy to miss in a table of coefficient summaries."
excerpt: "How many effective draws support a reported exceedance probability?"
math: true
---

A simulation may estimate tomorrow’s average gauge reading to three decimal places and still leave considerable doubt about whether the chance of crossing a warning level is one in fifty or one in a hundred.

For each predictive draw, an indicator records a one if the reading exceeds the threshold and a zero otherwise. Its average estimates the probability. The effective sample size that matters for this calculation is the one for the indicator sequence.

## Prepare the model for computation

Parameterization affects posterior geometry and numerical stability. Centered and noncentered forms can produce different computational behavior in hierarchical models. Scale parameters spanning several orders of magnitude may require rescaling or transformation. For constrained parameters, the transformation must preserve support and allow stable evaluation of the density and its derivatives.

Several checks are inexpensive before the first full fit.

- Can the log density be evaluated at reasonable parameter values?
- Do simulated data have the expected dimensions and units?
- Do transformed parameters remain finite under plausible inputs?
- Are constraints handled by the parameterization rather than by fragile penalties?
- Does a small artificial dataset produce interpretable output?

These checks help separate implementation errors from difficulties caused by the intended posterior distribution. For example, a divergent transition alone does not distinguish an incorrect transformation from problematic posterior geometry. Checking dimensions, support, and density evaluations on known inputs can eliminate some implementation explanations before the sampler is changed.

## Fit in stages

With a known initial level and fixed variances, tomorrow’s gauge reading has a Gaussian distribution. A normal tail area therefore provides an independent check on the simulated probability. A threshold below the mean makes a useful additional case. It can expose a routine that returns the lower tail when the calculation calls for the upper one.

The next fit allows the current level to be uncertain. A third fit estimates the variances as well. A discrepancy that first appears in the third calculation narrows the search considerably. With observed data, a short record containing a rise and a fall provides a useful intermediate test before fitting the full series.

The reduced example remains useful when a faster implementation becomes available. Saving the exact tail area alongside the inputs allows both implementations to be checked against the same independent calculation.

## MCMC diagnostics

For Markov chain Monte Carlo, convergence is not a single number. Multiple chains should start from dispersed initial values when possible. Rank plots, trace plots, split $$\hat R$$, effective sample size, divergences, tree depth, energy diagnostics, and Monte Carlo standard errors all provide different information.

For a stationary run with a suitable central limit theorem, a useful estimate of the Monte Carlo standard error is

$$
\sqrt{\widehat p(1-\widehat p)/N_{\rm eff}},
$$

where the effective sample size is for the indicator. With a probability near 0.01 and 1,000 effectively independent draws, that error is about 0.003. It is large compared with the probability. If the run contains no exceedances, substituting zero in this formula gives an especially misleading impression of precision.

Sometimes the conditional distribution of tomorrow’s reading is available given the state and the parameters. Averaging the conditional tail areas then avoids simulating a fresh reading at each iteration. The Monte Carlo error calculation uses this new sequence of probabilities.

Additional iterations can reduce Monte Carlo error when chains explore the relevant posterior regions. They do not ensure movement between separated modes or correct an invalid transformation. Persistent mixing problems require examination of the parameterization, prior assumptions, and sampling algorithm before a longer run is justified.

## Approximate inference diagnostics

Variational inference, Laplace approximations, expectation propagation, and other approximations need their own checks. A stable optimization objective does not guarantee a good approximation to the posterior. The approximation may understate uncertainty, miss dependence, or fail in tails.

For approximate inference, several comparisons are informative.

- sensitivity to initialization;
- agreement with a slower method on small cases;
- calibration under simulated data;
- stability of reported summaries under alternative approximation settings;
- clear identification of which posterior features the approximation is expected to preserve.

Describe which posterior features the approximation is designed to retain and which checks support its use. Agreement in posterior means, for example, does not establish agreement in variances or tail probabilities. Report numerical approximation error separately from uncertainty under the fitted model whenever it can be assessed.

The gauge also provides a reference calculation for approximate inference. With known variances, the filtering distribution of the current level is Gaussian. Comparing its moments with the approximate moments is a first check. Passing both distributions through the exceedance calculation can reveal a consequential tail error even when the variance estimates appear close.

## Record the run

Record the data version, code commit, random seeds, package versions, hardware or cluster environment, model configuration, and output paths when launching a run. For long jobs, retain logs that distinguish failures in model code from resource limits, missing files, and external services. These records should be written with the results, before the computing environment changes.

This record also protects interpretation. If a result changes, the analyst can ask whether the data changed, the code changed, the random seed changed, or the computational settings changed. Without that separation, the same analysis can become difficult to explain even to the person who ran it.

## Practical stopping rule for computation

If independent runs disagree in the last digit of a reported probability, fewer digits may suffice. If the difference changes whether a warning would be issued, the source of that disagreement matters. Additional iterations help once the chains explore the relevant distribution and the remaining error is Monte Carlo variation.

## References

- Vehtari, A., Gelman, A., Simpson, D., Carpenter, B., and Buerkner, P. "Rank-normalization, folding, and localization: An improved $$\hat R$$ for assessing convergence of MCMC." [Bayesian Analysis](https://projecteuclid.org/journals/bayesian-analysis/volume-16/issue-2/Rank-Normalization-Folding-and-Localization--An-Improved-R%cb%86-for/10.1214/20-BA1221.full).
- Stan Development Team. [Stan Reference Manual: MCMC diagnostics](https://mc-stan.org/docs/reference-manual/analysis.html).
