---
layout: post
published: true
title: "Simulation, recovery, and calibration"
date: 2024-11-01
updated: 2026-12-14
last_modified_at: 2026-12-14
theme: Bayesian workflow
tags: [bayesian-statistics, simulation, calibration]
series: "Bayesian workflow"
series_order: 3
description: "In a simulation the answer depends on which quantities vary from one record to the next."
excerpt: "A fixed parameter, a draw from the prior and a draw from the posterior lead to three different checks."
math: true
---

Consider a hundred simulated river records. In one experiment the gauge has the same measurement error variance throughout. In another, a fresh variance is drawn from its prior for each record. Both experiments can count how often an interval contains the variance that generated the data. What does each count estimate?

The first experiment concerns instruments of a particular precision. The second averages over the range of instruments represented by the prior. Good performance on average can conceal poor performance for the gauge at a particular site.

## Deterministic checks

The shortest record with a state transition already permits several checks. The first state determines the distribution of the second, a single likelihood contribution can be evaluated by hand, and the observation used for initialization can be traced through the likelihood to detect double counting. A fixed seed makes an error reproducible without revealing whether the arithmetic is correct.

A shifted time index, transposed design matrix, or incorrect scale conversion can produce plausible numerical output. Test these operations against known inputs before interpreting fitted parameters or predictions. Numerical tolerances should reflect the operation being checked, and failures should identify the input and expected result so they can be reproduced.

In the gauge model, independent measurement errors of variance $$r$$ imply that successive changes in readings have covariance $$-r$$ when the underlying daily increments are independent. A long simulated series provides a check on the sign. Setting observation noise to zero gives a second check. Every reading must then equal its simulated level. Only the second check is exact in finite samples.

## Fixed-parameter recovery

Choose a daily process variance and a gauge error variance, simulate a record, and fit the model without telling the fitting routine either value. Retain the simulated levels. Can the fit distinguish the two sources of variation? Do the estimated levels follow the river? The answers may differ when the record is short.

A single posterior interval that excludes the generating value is insufficient to diagnose a failure. Repeated simulations can assess bias and interval coverage under the specified mechanism. Parameter recovery and predictive accuracy can also differ: in overparameterized or partially identified models, several parameter settings may imply nearly identical predictive distributions.

Include both parameter estimates and observable implications in recovery checks. Limited recovery of a latent parameter restricts scientific claims about that parameter, even when predictions are accurate. If prediction is the primary target, evaluate the predictive distribution directly and specify which aspects of parameter uncertainty affect it.

## Prior predictive simulation

Prior predictive simulation checks the consequences of priors before the observed outcome is used. It answers a simple question: what kinds of data does this model think are plausible before fitting?

Nonlinear transformations and dynamic recursions can amplify the combined effects of prior assumptions. Broad parameter priors may imply impossible counts, explosive series, negative physical quantities after transformation, or implausibly smooth trajectories. Simulate the complete observation process to assess these outcomes; examining each marginal parameter prior separately may not reveal them.

Choose summaries on the scale of the intended analysis. For forecasting, inspect simulated trajectories and intervals. For regression, inspect outcome ranges over relevant covariate settings. For hierarchical models, examine between-group and within-group variation separately. Compare these implications with domain knowledge and document any revisions made before using the observed outcomes to fit the model.

## Repeated-sampling behavior

Sometimes the question is frequentist in form: if this procedure were used repeatedly under a specified data-generating mechanism, how often would intervals cover, how biased would estimates be, or how well calibrated would predictive probabilities be? This is a property of a procedure under a simulation design, not a universal property of Bayesian inference.

Repeated-sampling checks assess a procedure over a defined set of operating conditions. Include the sample sizes, parameter settings, and forms of misspecification relevant to the application. Calibration under the fitted model and calibration under a different generating mechanism are separate results; report the conditions under which each result was obtained.

## Simulation-based calibration

Simulation-based calibration, or SBC, checks whether the combination of prior, data simulation, and posterior computation is calibrated. The basic idea is to draw parameters from the prior, simulate data from the model, fit the model, and compare the true simulated parameter values with posterior draws. Under correct implementation and exact computation, the rank of the true value among posterior draws should be uniform, up to Monte Carlo error.

SBC can reveal discrepancies associated with biased computation, poor mixing, incorrect likelihoods, and coding errors. Each simulated dataset requires a fit, and interpretation must account for autocorrelation in posterior draws and the number of simulated datasets. Extreme datasets drawn under broad priors may require separate examination to identify where a computational discrepancy occurs.

The shape of SBC rank histograms is informative. U-shaped patterns can indicate underdispersed posteriors. Hump-shaped patterns can indicate overdispersion. Skew can indicate bias. But SBC should be interpreted with simulation uncertainty and with knowledge of the model geometry.

## Posterior predictive simulation

After fitting real data, posterior predictive simulation checks whether the fitted model can reproduce features of the observed data that matter for the target. This is not the same as parameter recovery. It asks whether replicated data from the fitted model resemble the observed data in relevant ways.

Choose posterior predictive summaries according to the features being modeled. For time series, relevant checks may include persistence, extremes, seasonality, and residual autocorrelation, with separate held-out assessment of forecast calibration. For grouped data, examine behavior within and between groups. For quantile models, assess predictions at the levels being reported.

## Sequence of simulation checks

The same simulation program can address three distinct questions.

| What changes across runs? | Diagnostic | Question |
| --- | --- | --- |
| Readings and states at fixed variances | Errors and interval coverage | How accurately does the fit recover these values? |
| Parameters from the prior, then states and readings | Posterior ranks of generated parameters | Are the ranks consistent with the proposed joint model and posterior algorithm? |
| Replicated records conditional on the observed data through the posterior | Runs of unusually high readings | Does the model resemble the observed river in this respect? |

The rank comparison requires exchangeability of the generated parameter and the posterior draws conditional on the data. Strong autocorrelation can invalidate that reference distribution. Even a perfect rank histogram can coexist with simulated rivers that bear little resemblance to the one under study.

## References

- Talts, S., Betancourt, M., Simpson, D., Vehtari, A., and Gelman, A. "Validating Bayesian inference algorithms with simulation-based calibration." [arXiv:1804.06788](https://arxiv.org/abs/1804.06788).
- Gabry, J., Simpson, D., Vehtari, A., Betancourt, M., and Gelman, A. "Visualization in Bayesian workflow." [Journal of the Royal Statistical Society: Series A](https://doi.org/10.1111/rssa.12378).
