---
layout: post
published: true
title: "Diagnosing fit and revising the model"
date: 2024-11-13
updated: 2026-12-14
last_modified_at: 2026-12-14
theme: Bayesian workflow
tags: [bayesian-statistics, diagnostics, model-checking]
series: "Bayesian workflow"
series_order: 4
description: "Three high readings in a row could say something about the river, the gauge or the dates attached to the data."
excerpt: "What would distinguish a forecast that reacts too slowly from a reading assigned to the wrong day?"
math: true
---

Suppose the gauge reads above the upper forecast limit three days in a row. Before adding a parameter for persistence, it is worth checking the dates. Shifting a rising hydrograph by one day can make a forecast look as though it responds too slowly to a storm.

Consider a forecast issued just before the rise. What information was available that evening? If the file labels a day by the end of the reporting period and the code uses its beginning, the apparent lag may be entirely attributable to the indexing convention.

## Start with the failure type

Even with the dates aligned, the interpretation of the band matters. A band for the underlying water level leaves out the noise in tomorrow’s reading. Counting observations outside it diagnoses a mismatch between the forecast and the verification data.

If the band describes the intended target, three possibilities remain. The code could evaluate the wrong distribution, the sampler could explore the intended distribution poorly, or the fitted model could miss the persistence of high water. A small case with a known answer can expose the first error. The other two require looking at the fit.

In Hamiltonian Monte Carlo, divergences may indicate difficult posterior geometry associated with parameterization, prior assumptions, limited information, or a coding error. The diagnostic identifies behavior to investigate, but additional checks are needed to distinguish these causes and choose a revision.

## The statistical computing folk theorem

The statistical computing folk theorem is an informal observation that computational difficulties can reveal problems in the model. Weak information, unrealistic priors, and parameterization can all produce difficult posterior geometry. Implementation errors and limitations of the chosen algorithm are alternative explanations, so computational failure alone does not establish model misspecification.

Increasing runtime is justified when additional draws reduce Monte Carlo error for a sampler that explores the relevant distribution. It does not correct an implementation error or ensure movement between poorly connected regions. Examine the geometry and numerical behavior before deciding whether more iterations address the observed failure.

## Localize the problem

Two complementary debugging experiments can isolate a problem. Simplify the current model until the failure disappears, and separately add components to a verified small model until the failure appears. Comparing the two sequences can identify the component, data subset, or interaction associated with the change in behavior.

Useful simplifications include:

- fixing selected parameters at reasonable values;
- reducing hierarchy depth;
- shortening a time series;
- removing one data source;
- fitting one group or one season;
- replacing a nonlinear component with a linear approximation;
- using simulated data with known parameters.

These reductions should be temporary and documented. They are not the final analysis. They are diagnostic experiments.

## Posterior predictive checks

Posterior predictive checks compare observed data with data replicated from the fitted model. Select discrepancies that address the reported target, and document any additional checks suggested by the results. Agreement in a marginal distribution does not establish agreement in extremes, temporal dependence, spatial structure, or subgroup behavior.

Replicating gauge readings at the fitted water levels isolates the behavior of the measurement model. Generating fresh water levels as well makes it possible to ask how often the model produces long stretches of high water. A simulation that retains the observed peak in every replicate can say little about how frequently such peaks arise.

For the gauge, fix a warning level and count the longest run above it in each replicated record. Use the same calendar and missing-data rule throughout. A missing day might break a run in the recorded series without interrupting the physical event. Replicates of the recorded series must reproduce that gap.

The total number of exceedances helps interpret the run lengths. If the count looks ordinary but runs are unusually long, increasing the variance to produce more high readings may do little for the timing of those readings.

## Revise one assumption at a time when possible

An initial revision might allow weak persistence in daily changes while leaving the measurement equation alone. Changing both components at once makes it difficult to determine how much of an improvement in run lengths comes from persistence.

Assess whether a discrepancy changes the target estimate, conflicts with a scientific assumption, or limits the reported interpretation. Additional flexibility can improve in-sample agreement while increasing computational cost or weakening identification. Evaluate the proposed revision using the original diagnostic and the predictive or inferential criterion specified for the analysis.

## Sensitivity analysis

Some assumptions are poorly identified by the available data. Priors on weakly identified parameters, missing-data mechanisms, tail behavior, and extrapolation rules may therefore require sensitivity analysis. Specify plausible alternatives and compare the resulting target summaries. Report which conclusions remain stable and which depend on a particular assumption.

Sensitivity analysis should be reported in a way that connects to the decision or scientific statement. If a forecast ranking changes under a plausible prior, say so. If an interval endpoint is stable but a latent parameter is not, separate those results. If the data do not identify a mechanism, the report should not imply that they do.

## A revision loop

The original and revised models can now be compared at the same warning level. A revised model that reproduces the duration of high water by making high readings much too common has traded one discrepancy for another.

What evidence would weaken the persistence explanation? Suppose the runs look typical and the errors occur only during the use of a replacement gauge. Its calibration records would be a good place to look before adding another component to the river model.

## References

- Gabry, J., Simpson, D., Vehtari, A., Betancourt, M., and Gelman, A. "Visualization in Bayesian workflow." [Journal of the Royal Statistical Society: Series A](https://doi.org/10.1111/rssa.12378).
- Betancourt, M. "A conceptual introduction to Hamiltonian Monte Carlo." [arXiv:1701.02434](https://arxiv.org/abs/1701.02434).
