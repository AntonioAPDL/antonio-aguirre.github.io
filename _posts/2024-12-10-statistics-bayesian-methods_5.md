---
layout: post
published: true
title: "Comparing river forecasts with data available at the time"
date: 2024-12-02
updated: 2026-12-15
last_modified_at: 2026-12-15
theme: Bayesian workflow
tags: [bayesian-statistics, forecasting, model-comparison]
series: "Bayesian workflow"
series_order: 5
description: "Wednesday’s gauge reading can help reconstruct Tuesday’s flood peak. A forecast issued on Monday cannot use it."
excerpt: "Combining two forecasts on Monday requires weights estimated before Tuesday’s reading arrives."
math: true
---

Suppose Tuesday’s gauge reading is missing from the archive. Wednesday’s reading can help reconstruct it. A forecast issued on Monday evening has to do without that information.

During a flood, a high reading on Wednesday provides information about when the river started rising. A model that uses neighboring days to reconstruct the peak might still be poor at anticipating it.

| Task | Last reading before the gap | Is Wednesday available? |
| --- | --- | --- |
| Reconstruct Tuesday in the archive | Monday | Yes |
| Forecast Tuesday from Monday evening | Monday | No |

One way to evaluate the forecasts is to move the cutoff through the record, retaining the predictions made at each origin. The methods then face the same issue dates, forecast horizon and verification readings.

## Paired score differences during a flood
{: #proper-scores-and-uncertainty}

A forecast of the entire distribution can be scored with the continuous ranked probability score. For a forecast of the 90th percentile alone, quantile check loss assigns nine times as much cost to a unit of underprediction as to a unit of overprediction. A comparison of the two river models can give different rankings under these criteria, even on exactly the same days.

For each origin $$t$$, subtract the loss of the simpler forecast from the loss of the more elaborate one. Negative values favor the more elaborate forecast. The mean of these paired differences estimates the change in average loss on the dates both methods cover. If one method fails mainly during storms, those failures deserve a separate count. Restricting attention to the easy days changes the comparison.

A week of errors during a single flood carries less independent information than seven unrelated events. For uncertainty in the mean difference, consider a block resampling scheme that keeps adjacent origins together when the record and dependence structure support it. When the record contains only a few floods, the individual event comparisons are often more informative.

Losses by lead time can reveal a difference obscured by the overall average. For a comparison during high water, Monday’s observed level provides a grouping variable available at issue time. Selecting only Tuesdays that subsequently flooded changes the incentive of a proper score. A forecast that always predicts a flood would look very good on that subset.

## Validation by forecast origin
{: #cross-validation-design}

Cross-validation estimates predictive performance under a specific data-generating and data-splitting scheme. The split design is part of the estimand. For independent and identically distributed rows, random folds may be reasonable. For time series, blocked or rolling-origin validation is often more appropriate. For hierarchical data, leaving out groups may answer a different question than leaving out observations within known groups.

All preprocessing that would be unavailable at prediction time should happen inside each training fold. This includes scaling, feature selection, imputation, tuning, and sometimes transformation choices. Otherwise the validation score can be too optimistic.

## When PSIS-LOO estimates a different task
{: #psis-loo-and-diagnostics}

Pareto-smoothed importance sampling leave-one-out cross-validation reuses posterior draws from the full-data fit to estimate leave-one-out predictive accuracy. Large Pareto $$k$$ values indicate unreliable importance-sampling estimates. Depending on the source of the problem, further analysis may require exact refits for affected observations, a different validation design, or a revision of the model.

PSIS-LOO estimates pointwise out-of-sample predictive accuracy under a leave-one-observation structure. It does not automatically validate time-series extrapolation, new-group prediction, or decisions with asymmetric costs. The interpretation depends on whether the leave-one-out task matches the target.

## Stacking predictive distributions
{: #stacking}

The 90th percentile of a mixture generally differs from the weighted average of the two component 90th percentiles. To obtain the former, combine the two distribution functions at each height and find the first height at which the mixture reaches 0.9. A model that assigns more probability to large rises can change that crossing even with a modest weight.

Stacking combines predictive distributions using weights estimated under a validation criterion. Models can contribute different predictive features, so a combination may score better than any individual member. Its performance must still be evaluated under the stated prediction task, with the weight-estimation step included in the evaluation design.

A stacking weight describes a model’s contribution to the combination under the chosen predictive criterion. Two models may produce nearly identical forecasts on ordinary days. A difference on a handful of flood days can then have considerable influence on the fitted weights. Interpreting those weights as posterior model probabilities would give those few events a different meaning.

## Bayesian model averaging

Bayesian model averaging uses posterior model probabilities defined by a model space, model-specific priors, and prior probabilities on models. Its interpretation depends on those specifications and on the stability of the marginal-likelihood calculation. When candidates arise through successive diagnostic revisions, describe how that collection was constructed. Predictive comparison or stacking may be more suitable if the objective is forecast accuracy over this selected collection rather than inference about model probabilities.

## Projection predictive inference

Projection predictive inference seeks a reduced model that approximates a fitted reference model's predictions. The reference model is fitted first, and candidate reductions are assessed relative to its predictive distribution. This separates predictive reduction from an unrestricted search for the best noisy validation score among independently fitted small models.

For example, an upstream gauge may transmit readings too late for the evening forecast. A reference model can incorporate those readings. Projection then asks how closely a model based on the local gauge alone can reproduce the reference predictions. Later dates when the upstream reading actually arrived late provide a test of the reduced model.

## The Monday forecast record
{: #what-to-report}

Each Monday, both models are refitted using readings through that evening. Their Tuesday distributions are combined using weights estimated from earlier one-day forecasts. The date of the last weight update belongs in the record. If Tuesday’s reading influenced those weights, the comparison has slipped back toward reconstruction.

## References

- Vehtari, A., Gelman, A., and Gabry, J. "Practical Bayesian model evaluation using leave-one-out cross-validation and WAIC." [Statistics and Computing](https://doi.org/10.1007/s11222-016-9696-4).
- Yao, Y., Vehtari, A., Simpson, D., and Gelman, A. "Using stacking to average Bayesian predictive distributions." [Bayesian Analysis](https://doi.org/10.1214/17-BA1091).
