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
excerpt: "How many useful draws do I have for the event I actually plan to report?"
math: true
---

Suppose I want the probability that tomorrow’s gauge reading exceeds a warning level. My simulation might estimate the average reading to three decimal places and still leave me unsure whether the chance of an exceedance is one in fifty or one in a hundred.

For each predictive draw I record a one if the reading exceeds the threshold and a zero otherwise. The mean of that sequence estimates the probability. When I ask for an effective sample size, it’s this sequence I have in mind.

## Prepare the model for computation

Parameterization affects posterior geometry and numerical stability. Centered and noncentered forms can produce different computational behavior in hierarchical models. Scale parameters spanning several orders of magnitude may require rescaling or transformation. For constrained parameters, the transformation must preserve support and allow stable evaluation of the density and its derivatives.

Before fitting the full model, I prefer to check the following:

- Can the log density be evaluated at reasonable parameter values?
- Do simulated data have the expected dimensions and units?
- Do transformed parameters remain finite under plausible inputs?
- Are constraints handled by the parameterization rather than by fragile penalties?
- Does a small artificial dataset produce interpretable output?

These checks help separate implementation errors from difficulties caused by the intended posterior distribution. For example, a divergent transition alone does not distinguish an incorrect transformation from problematic posterior geometry. Checking dimensions, support, and density evaluations on known inputs can eliminate some implementation explanations before the sampler is changed.

## Fit in stages

For the gauge I’d first fix both variances and start from a known level. Tomorrow’s reading is then Gaussian. I can compare my simulated exceedance probability with a normal tail area, including a case where the threshold lies below the mean. That second case catches an easy mistake, returning the lower tail instead of the upper one.

Next I’d let the current level be uncertain, then estimate the variances. If the discrepancy appears only after the last change, I know which part of the calculation to investigate. On real data I’d start with a short stretch that includes a rise and a fall before fitting the entire record.

There’s a practical benefit to keeping the small case. When a faster implementation becomes available I can rerun it before committing to a long comparison. I keep the exact tail area alongside the inputs so that the old sampler never becomes the definition of the right answer.

## MCMC diagnostics

For Markov chain Monte Carlo, convergence is not a single number. Multiple chains should start from dispersed initial values when possible. Rank plots, trace plots, split $$\hat R$$, effective sample size, divergences, tree depth, energy diagnostics, and Monte Carlo standard errors all provide different information.

For a stationary run with a suitable central limit theorem, a useful estimate of the Monte Carlo standard error is

$$
\sqrt{\widehat p(1-\widehat p)/N_{\rm eff}},
$$

where the effective sample size is for the indicator. With a probability near 0.01 and 1,000 effectively independent draws, that error is about 0.003. It is large compared with the probability. If I see no exceedances, substituting zero in this formula gives an especially misleading impression of precision.

When I know the conditional distribution of tomorrow’s reading given a state and the parameters, I can average conditional tail areas instead of simulating a fresh reading each time. I then estimate Monte Carlo error from that new sequence.

Additional iterations can reduce Monte Carlo error when chains explore the relevant posterior regions. They do not ensure movement between separated modes or correct an invalid transformation. Persistent mixing problems require examination of the parameterization, prior assumptions, and sampling algorithm before a longer run is justified.

## Approximate inference diagnostics

Variational inference, Laplace approximations, expectation propagation, and other approximations need their own checks. A stable optimization objective does not guarantee a good approximation to the posterior. The approximation may understate uncertainty, miss dependence, or fail in tails.

For approximate inference, I look for:

- sensitivity to initialization;
- agreement with a slower method on small cases;
- calibration under simulated data;
- stability of reported summaries under alternative approximation settings;
- clear identification of which posterior features the approximation is expected to preserve.

Describe which posterior features the approximation is designed to retain and which checks support its use. Agreement in posterior means, for example, does not establish agreement in variances or tail probabilities. Report numerical approximation error separately from uncertainty under the fitted model whenever it can be assessed.

For this example I can get a useful reference without fitting the full model by MCMC. With known variances the filtering distribution of the current level is Gaussian. I’d compare the approximate mean and variance with that calculation, then pass both distributions through the same exceedance calculation. A small discrepancy in variance can be much easier to see in the tail area.

## Record the run

Record the data version, code commit, random seeds, package versions, hardware or cluster environment, model configuration, and output paths when launching a run. For long jobs, retain logs that distinguish failures in model code from resource limits, missing files, and external services. These records should be written with the results, before the computing environment changes.

This record also protects interpretation. If a result changes, the analyst can ask whether the data changed, the code changed, the random seed changed, or the computational settings changed. Without that separation, the same analysis can become difficult to explain even to the person who ran it.

## Practical stopping rule for computation

If another run changes the last digit of a probability I plan to publish, I can usually report fewer digits. If it changes which side of a warning threshold I’m on, I need to find out why. I’d check the chains first and extend them if the remaining problem is Monte Carlo error. Generating more draws from the wrong region only makes the average there more precise.

## References

- Vehtari, A., Gelman, A., Simpson, D., Carpenter, B., and Buerkner, P. "Rank-normalization, folding, and localization: An improved $$\hat R$$ for assessing convergence of MCMC." [Bayesian Analysis](https://projecteuclid.org/journals/bayesian-analysis/volume-16/issue-2/Rank-Normalization-Folding-and-Localization--An-Improved-R%cb%86-for/10.1214/20-BA1221.full).
- Stan Development Team. [Stan Reference Manual: MCMC diagnostics](https://mc-stan.org/docs/reference-manual/analysis.html).
