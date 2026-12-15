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

Suppose the gauge reads above my forecast interval three days in a row. I’d start with the dates. Shifting a rising hydrograph by a day can make a forecast look as though it responds too slowly to a storm.

I’d take one forecast issued just before the rise and reconstruct the information available that evening. If the file labels a day by the end of the reporting period and my code uses its beginning, I can account for an apparent lag without changing a single parameter.

## Start with the failure type

Once the dates line up I’d check what the band represents. A band for the underlying water level leaves out the noise in tomorrow’s reading. Counting observations outside it diagnoses a mismatch between the forecast and the verification data.

If the target agrees, I can separate three other possibilities. The code could evaluate the wrong distribution, the sampler could explore the intended distribution poorly, or the fitted model could miss the persistence of high water. I can reproduce the first on a small known case. The other two require looking at the fit.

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

There are two ways I might simulate a new record. If I keep the fitted water levels and generate fresh gauge errors, I can look for unusual measurement noise. If I also generate new levels, I can ask whether the river model produces long stretches of high water. Keeping the observed peak in every replicate would make that second question hard to answer.

For the gauge, fix a warning level and count the longest run above it in each replicated record. Use the same calendar and missing-data rule throughout. A missing day might break a run in the recorded series without interrupting the physical event. If my question concerns the recorded series, I have to reproduce that gap.

I’d compare run lengths alongside the total number of exceedances. If the count looks ordinary but runs are unusually long, increasing the variance to produce more high readings may do little for the timing of those readings.

## Revise one assumption at a time when possible

Suppose I replace independent daily changes with a weakly persistent process. I’d leave the measurement equation alone on the first pass. Otherwise, if the run lengths improve, it will be difficult to say how much credit belongs to the additional persistence.

Assess whether a discrepancy changes the target estimate, conflicts with a scientific assumption, or limits the reported interpretation. Additional flexibility can improve in-sample agreement while increasing computational cost or weakening identification. Evaluate the proposed revision using the original diagnostic and the predictive or inferential criterion specified for the analysis.

## Sensitivity analysis

Some assumptions are poorly identified by the available data. Priors on weakly identified parameters, missing-data mechanisms, tail behavior, and extrapolation rules may therefore require sensitivity analysis. Specify plausible alternatives and compare the resulting target summaries. Report which conclusions remain stable and which depend on a particular assumption.

Sensitivity analysis should be reported in a way that connects to the decision or scientific statement. If a forecast ranking changes under a plausible prior, say so. If an interval endpoint is stable but a latent parameter is not, separate those results. If the data do not identify a mechanism, the report should not imply that they do.

## A revision loop

I’d try persistent changes in level and repeat the run-length comparison, keeping the threshold fixed. I’d save the earlier fit too. If the revised model gets the durations right by making high water much too common, I’ve traded one discrepancy for another.

What would change my mind about persistence? Suppose the runs look typical, and the errors all occur during the use of one replacement gauge. I’d go back to the measurement equation and look for calibration records before adding another river process.

## References

- Gabry, J., Simpson, D., Vehtari, A., Betancourt, M., and Gelman, A. "Visualization in Bayesian workflow." [Journal of the Royal Statistical Society: Series A](https://doi.org/10.1111/rssa.12378).
- Betancourt, M. "A conceptual introduction to Hamiltonian Monte Carlo." [arXiv:1701.02434](https://arxiv.org/abs/1701.02434).
