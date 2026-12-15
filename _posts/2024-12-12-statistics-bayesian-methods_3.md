---
layout: post
published: true
title: "Simulation checks for a Bayesian river model"
date: 2024-11-01
updated: 2026-12-15
last_modified_at: 2026-12-15
theme: Bayesian workflow
tags: [bayesian-statistics, simulation, calibration]
series: "Bayesian workflow"
series_order: 3
description: "Holding the gauge variance fixed tests recovery at one precision. Drawing it from the prior changes the population of records under study."
excerpt: "Which quantities vary from one simulated river record to the next?"
math: true
---

Consider a hundred simulated river records. In one experiment the gauge has the same measurement error variance throughout. In another, a fresh variance is drawn from its prior for each record. Both experiments can count how often an interval contains the variance that generated the data. What does each count estimate?

The first experiment concerns instruments of a particular precision. The second averages over the range of instruments represented by the prior. Good performance on average can conceal poor performance for the gauge at a particular site.

## Checks with two consecutive readings
{: #deterministic-checks}

The shortest record with a state transition already permits several checks. The first state determines the distribution of the second, a single likelihood contribution can be evaluated by hand, and the observation used for initialization can be traced through the likelihood to detect double counting. A fixed seed makes an error reproducible without revealing whether the arithmetic is correct.

A shifted time index, transposed design matrix, or incorrect scale conversion can produce plausible numerical output. Test these operations against known inputs before interpreting fitted parameters or predictions. Numerical tolerances should reflect the operation being checked, and failures should identify the input and expected result so they can be reproduced.

In the gauge model, independent measurement errors of variance $$r$$ imply that successive changes in readings have covariance $$-r$$ when the underlying daily increments are independent. A long simulated series provides a check on the sign. Setting observation noise to zero gives a second check. Every reading must then equal its simulated level. Only the second check is exact in finite samples.

## Fixed-parameter recovery

Choose a daily process variance and a measurement variance. Simulate a record and fit the model with both variances unknown. Retaining the simulated levels allows a direct comparison of each estimated level with its generating value. A short record may track the river closely while giving little information about either variance.

A single posterior interval that excludes the generating value is insufficient to diagnose a failure. Repeated simulations can assess bias and interval coverage under the specified mechanism. Parameter recovery and predictive accuracy can also differ: in overparameterized or partially identified models, several parameter settings may imply nearly identical predictive distributions.

Include both parameter estimates and observable implications in recovery checks. Limited recovery of a latent parameter restricts scientific claims about that parameter, even when predictions are accurate. If prediction is the primary target, evaluate the predictive distribution directly and specify which aspects of parameter uncertainty affect it.

## Repeated sampling at fixed settings
{: #repeated-sampling-behavior}

Repeating the fit at the same pair of variances gives estimates of bias and interval coverage for that setting. For example, the proportion of intervals containing the true measurement variance estimates coverage for an instrument of that precision.

Vary the length of the record and repeat the experiment at other pairs of variances. A separate experiment could introduce serial dependence in the instrument errors while leaving the fitting procedure unchanged. Report those coverage estimates separately so a failure under correlated errors can be distinguished from a failure under the assumed model.

## Prior predictive simulation

For a prior predictive record, draw both variances and the initial level from their joint prior. Generate the daily changes, then the readings. A record of the same length as the observed series allows the range of simulated water levels to be compared with plausible heights at the site.

Daily increments that look modest in isolation can accumulate over a season. A few draws with high process variance may generate implausible flood peaks. A large measurement variance produces a different signature, with sharp reversals in consecutive readings even during a quiet week.

At this site, a hydrologist might compare the largest simulated overnight rise with the height of the bank. At several sites, variation between rivers may be as revealing as the variation from day to day within each river. A revision to the prior made after inspecting the observed flood record should be documented separately.

## Simulation-based calibration

In simulation-based calibration (SBC), each repetition begins with a fresh parameter draw from the prior. The simulator generates the observations and the fitting routine returns posterior draws. For a continuous scalar parameter, conditional on the simulated data, the generating value and independent exact posterior draws are exchangeable. The rank of the generating value among those draws is therefore discrete uniform.

SBC can reveal discrepancies associated with biased computation, poor mixing, incorrect likelihoods, and coding errors. Each simulated dataset requires a fit, and interpretation must account for autocorrelation in posterior draws and the number of simulated datasets. Extreme datasets drawn under broad priors may require separate examination to identify where a computational discrepancy occurs.

A U-shaped rank histogram can suggest underdispersion. A concentration of ranks near the center can indicate overdispersion, and a concentration near one end can indicate bias. Each shape has other possible explanations, including dependence between draws. Finite repetitions also produce irregular counts even under exact sampling.

## Posterior predictive simulation

For each posterior draw, simulate a gauge record and count the longest run above the warning level. Where does the observed run fall in that distribution? Replicating observations at the fitted levels checks the instrument model. Simulating new paths also tests whether the model can sustain a rise.

The comparison must use the same recording schedule and definition of a run. A missing reading during the crest can split one event into two. Forecast calibration requires a separate check on observations withheld from fitting.

## Three experiments with the same simulator
{: #sequence-of-simulation-checks}

| What changes across runs? | Diagnostic | Question |
| --- | --- | --- |
| Readings and states at fixed variances | Errors and interval coverage | How accurately does the fit recover these values? |
| Parameters from the prior, then states and readings | Posterior ranks of generated parameters | Are the ranks consistent with the proposed joint model and posterior algorithm? |
| Replicated records conditional on the observed data through the posterior | Runs of unusually high readings | Does the model resemble the observed river in this respect? |

The rank comparison requires exchangeability of the generated parameter and the posterior draws conditional on the data. Strong autocorrelation can invalidate that reference distribution. Even a perfect rank histogram can coexist with simulated rivers that bear little resemblance to the one under study.

## References

- Talts, S., Betancourt, M., Simpson, D., Vehtari, A., and Gelman, A. "Validating Bayesian inference algorithms with simulation-based calibration." [arXiv:1804.06788](https://arxiv.org/abs/1804.06788).
- Gabry, J., Simpson, D., Vehtari, A., Betancourt, M., and Gelman, A. "Visualization in Bayesian workflow." [Journal of the Royal Statistical Society: Series A](https://doi.org/10.1111/rssa.12378).
