---
layout: post
published: true
title: "Three days above the forecast limit"
date: 2024-11-13
updated: 2026-12-15
last_modified_at: 2026-12-15
theme: Bayesian workflow
tags: [bayesian-statistics, diagnostics, model-checking]
series: "Bayesian workflow"
series_order: 4
description: "A date error, a replacement gauge and a persistent rise can leave similar runs of forecast errors."
excerpt: "The total number of exceedances can look ordinary even when they occur in unusually long runs."
math: true
---

Suppose the gauge reads above the upper forecast limit three days in a row. The first suspect is the date on each reading. Shifting a rising hydrograph by one day can make a forecast look as though it responds too slowly to a storm.

Consider a forecast issued just before the rise. What information was available that evening? If the file labels a day by the end of the reporting period and the code uses its beginning, the apparent lag may be entirely attributable to the indexing convention.

## Which observations does the band cover?
{: #start-with-the-failure-type}

A band for the underlying level omits the measurement error in the reading used to check it. Even with the dates aligned, the observed series can cross that band too often simply because the forecast and the verification record describe different quantities.

If the band describes the intended target, three explanations deserve investigation. The code could evaluate the wrong distribution, the sampler could explore the intended distribution poorly, or the fitted model could miss the persistence of high water. A small case with a known answer can expose the first error. The other two require looking at the fit.

In Hamiltonian Monte Carlo, divergences may indicate difficult posterior geometry associated with parameterization, prior assumptions, limited information, or a coding error. The diagnostic identifies behavior to investigate, but additional checks are needed to distinguish these causes and choose a revision.

## The statistical computing folk theorem

The statistical computing folk theorem is an informal observation that computational difficulties can reveal problems in the model. Weak information, unrealistic priors, and parameterization can all produce difficult posterior geometry. Implementation errors and limitations of the chosen algorithm are alternative explanations, so computational failure alone does not establish model misspecification.

Increasing runtime is justified when additional draws reduce Monte Carlo error for a sampler that explores the relevant distribution. It does not correct an implementation error or ensure movement between poorly connected regions. Examine the geometry and numerical behavior before deciding whether more iterations address the observed failure.

## Isolating a faulty component
{: #localize-the-problem}

Two complementary debugging experiments can isolate a problem. Simplify the current model until the failure disappears, and separately add components to a verified small model until the failure appears. Comparing the two sequences can identify the component, data subset, or interaction associated with the change in behavior.

For a short stretch of the gauge record, fix the measurement variance at a value supported by an instrument calibration. If sampling improves, repeat the fit with that variance free and the process variance fixed. The contrast can reveal which component is weakly identified. A simulated record with known variances can then test whether the fitting routine recovers them.

Record which simplification removed the failure, then restore the omitted component and repeat the check. An error that returns only when two components are present may lie in the way their parameters enter the observation equation.

## Runs above the warning level
{: #posterior-predictive-checks}

Posterior predictive checks compare observed data with data replicated from the fitted model. Select discrepancies that address the reported target, and document any additional checks suggested by the results. Agreement in a marginal distribution does not establish agreement in extremes, temporal dependence, spatial structure, or subgroup behavior.

Replicating gauge readings at the fitted water levels isolates the behavior of the measurement model. Generating fresh water levels as well makes it possible to ask how often the model produces long stretches of high water. A simulation that retains the observed peak in every replicate can say little about how frequently such peaks arise.

For the gauge, fix a warning level and count the longest run above it in each replicated record. Use the same calendar and missing-data rule throughout. A missing day might break a run in the recorded series without interrupting the physical event. Replicates of the recorded series must reproduce that gap.

The total number of exceedances helps interpret the run lengths. If the count looks ordinary but runs are unusually long, increasing the variance to produce more high readings may do little for the timing of those readings.

## Persistence in daily changes
{: #revise-one-assumption-at-a-time-when-possible}

An initial revision might allow weak persistence in daily changes while leaving the measurement equation alone. Changing both components at once makes it difficult to determine how much of an improvement in run lengths comes from persistence.

A longer run above the warning level may now look quite ordinary in the replicated records. The next comparison is the probability assigned to a rise on the day before it began. A model can reproduce the duration of a flood once it starts and still give little advance warning.

## Sensitivity to priors and measurement error
{: #sensitivity-analysis}

A short series may give little information about the precision of the instrument. Repeat the fit with two plausible priors based on the range of measurement errors observed during calibration. Compare the resulting warnings on the same dates.

For example, two priors on the measurement variance may give nearly identical upper forecast limits while implying different amounts of daily variation in the river. The warning decision could survive that sensitivity analysis even though a physical interpretation of the process variance would be difficult to defend.

## Evidence against persistence
{: #a-revision-loop}

The original and revised models can now be compared at the same warning level. A revised model that reproduces the duration of high water by making high readings much too common has traded one discrepancy for another.

If run lengths look typical and the errors cluster on the dates a replacement gauge was in service, the calibration records for that instrument offer a more direct test of the explanation.

## References

- Gabry, J., Simpson, D., Vehtari, A., Betancourt, M., and Gelman, A. "Visualization in Bayesian workflow." [Journal of the Royal Statistical Society: Series A](https://doi.org/10.1111/rssa.12378).
- Betancourt, M. "A conceptual introduction to Hamiltonian Monte Carlo." [arXiv:1701.02434](https://arxiv.org/abs/1701.02434).
