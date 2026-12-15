---
layout: post
published: true
title: "Comparing and combining predictive models"
date: 2024-12-02
updated: 2026-12-14
last_modified_at: 2026-12-14
theme: Bayesian workflow
tags: [bayesian-statistics, forecasting, model-comparison]
series: "Bayesian workflow"
series_order: 5
description: "A missing day and a future day give different tests of the same river model."
excerpt: "When can I use Wednesday’s observation to predict Tuesday’s reading?"
math: true
---

Suppose I remove Tuesday’s gauge reading and leave Wednesday’s in the record. I’ve made a reasonable test of how well I can fill a gap. If I had issued the forecast on Monday evening, though, I wouldn’t have had Wednesday’s reading.

That extra observation can matter quite a bit during a flood. A high reading on Wednesday tells me something about when the river started rising. A model that uses neighboring days to reconstruct the peak might still be poor at anticipating it.

| Task | Last reading before the gap | Can I use Wednesday? |
| --- | --- | --- |
| Reconstruct Tuesday in the archive | Monday | Yes |
| Forecast Tuesday from Monday evening | Monday | No |

For the forecast I would move the cutoff through the record and keep the predictions made at each origin. Each model gets the same set of issue dates, the same horizon and the same verification readings.

## Proper scores and uncertainty

For probabilistic forecasts, proper scoring rules reward calibrated and sharp predictive distributions. Log predictive density, continuous ranked probability score, energy score, variogram score, interval score, and quantile score emphasize different features. The score should be chosen because it matches the target, not because it is convenient.

For each origin $$t$$, subtract the loss of the simpler forecast from the loss of the more elaborate one. Negative values favor the more elaborate forecast. The mean of these paired differences tells me how much I gain on the dates both methods cover. If one method fails mainly during storms, I would report those missing forecasts separately. Restricting attention to the easy days changes the comparison.

A week of errors during a single flood carries less independent information than seven unrelated events. For uncertainty in the mean difference, consider a block resampling scheme that keeps adjacent origins together when the record and dependence structure support it. With very few floods I’d show the results event by event.

I’d also report losses by lead time. For a high-water comparison I can group forecasts by Monday’s observed level when it was available at issue time. Selecting only the Tuesdays that flooded after seeing the outcomes would change the incentive of a proper score. A forecast that always predicts a flood would look very good on that subset.

## Cross-validation design

Cross-validation estimates predictive performance under a specific data-generating and data-splitting scheme. The split design is part of the estimand. For independent and identically distributed rows, random folds may be reasonable. For time series, blocked or rolling-origin validation is often more appropriate. For hierarchical data, leaving out groups may answer a different question than leaving out observations within known groups.

All preprocessing that would be unavailable at prediction time should happen inside each training fold. This includes scaling, feature selection, imputation, tuning, and sometimes transformation choices. Otherwise the validation score can be too optimistic.

## PSIS-LOO and diagnostics

Pareto-smoothed importance sampling leave-one-out cross-validation reuses posterior draws from the full-data fit to estimate leave-one-out predictive accuracy. Large Pareto $$k$$ values indicate unreliable importance-sampling estimates. Depending on the source of the problem, further analysis may require exact refits for affected observations, a different validation design, or a revision of the model.

PSIS-LOO estimates pointwise out-of-sample predictive accuracy under a leave-one-observation structure. It does not automatically validate time-series extrapolation, new-group prediction, or decisions with asymmetric costs. The interpretation depends on whether the leave-one-out task matches the target.

## Stacking

Perhaps the simpler model does well on ordinary days while the other puts more mass on large rises. If I want a forecast distribution for tomorrow, I can try combining their predictive distributions and check the combination on later days. Averaging two reported 90th percentiles would generally give a different answer from taking the 90th percentile of the mixture.

Stacking combines predictive distributions using weights estimated under a validation criterion. Models can contribute different predictive features, so a combination may score better than any individual member. Its performance must still be evaluated under the stated prediction task, with the weight-estimation step included in the evaluation design.

Stacking weights should not be read as posterior probabilities that each model is true. They are optimization weights for prediction under a specified criterion and validation design. A model can receive a high stacking weight because it complements other models, not because it is the most plausible data-generating mechanism. Conversely, a useful diagnostic model may receive a low weight because it adds little to the ensemble.

## Bayesian model averaging

Bayesian model averaging uses posterior model probabilities defined by a model space, model-specific priors, and prior probabilities on models. Its interpretation depends on those specifications and on the stability of the marginal-likelihood calculation. When candidates arise through successive diagnostic revisions, describe how that collection was constructed. Predictive comparison or stacking may be more suitable if the objective is forecast accuracy over this selected collection rather than inference about model probabilities.

## Projection predictive inference

Projection predictive inference seeks a reduced model that approximates a fitted reference model's predictions. The reference model is fitted first, and candidate reductions are assessed relative to its predictive distribution. This separates predictive reduction from an unrestricted search for the best noisy validation score among independently fitted small models.

For instance, a second gauge upstream may be useful but often report late. I could use it in a reference model and ask how closely a model based on the local gauge alone reproduces the reference predictions. I’d still check the reduced model on later dates when the upstream reading is genuinely unavailable.

## What to report

For the gauge I’d finish with one line describing the next forecast. For example, I’ll use all readings through Monday, refit both models, and combine their Tuesday distributions with weights estimated from earlier one-day forecasts. I would record when I last estimated those weights. If I chose them after seeing Tuesday, I’ve lost the very distinction that motivated the comparison.

## References

- Vehtari, A., Gelman, A., and Gabry, J. "Practical Bayesian model evaluation using leave-one-out cross-validation and WAIC." [Statistics and Computing](https://doi.org/10.1007/s11222-016-9696-4).
- Yao, Y., Vehtari, A., Simpson, D., and Gelman, A. "Using stacking to average Bayesian predictive distributions." [Bayesian Analysis](https://doi.org/10.1214/17-BA1091).
