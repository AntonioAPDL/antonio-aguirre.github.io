---
layout: post
published: true
title: "Evaluating a forecast after a missed flood peak"
date: 2024-12-19
updated: 2026-12-15
last_modified_at: 2026-12-15
theme: Bayesian workflow
tags: [bayesian-statistics, reproducibility, reporting]
series: "Bayesian workflow"
series_order: 6
description: "The week that prompted a model revision has already influenced the choice of model."
excerpt: "A forecast log records when the model changed and which observations were available for each forecast."
math: true
---

Suppose a forecaster changes the river model after inspecting the largest error of the week. The new model assigns more probability to a sustained rise. Replaying the week with the revised model produces a better forecast of the peak.

Would the forecaster have chosen that model on Monday? The observations available at the time were sufficient to fit its parameters, but the decision to change the model came later.

## Exploration and prospective evaluation
{: #different-working-modes}

A rough fit to a few days of observations can help trace an unexpected rise. Publishing a warning probability from that fit requires evidence about the accuracy of the approximation in the upper tail. A modest change in the posterior variance, for instance, may have little effect on the expected level and still change the warning decision.

A validation set consulted repeatedly during development contributes to model selection. Its results should not then be described as an untouched final evaluation. Similarly, an exploratory fit needs further computational checks before reporting, and selection from many alternatives should be disclosed. Specify the transition to final evaluation and which model choices are fixed at that stage.

## Stopping criteria for the warning forecast
{: #practical-stopping-criteria}

Consider an agency that issues a warning when the forecast probability exceeds a specified threshold. For a probability far from the threshold, further simulation may add decimal places without changing the warning. Near the threshold, the agency may need to specify how much numerical uncertainty it can accept before asking for another run.

The choice of model presents a separate stopping decision. A persistence term might improve the forecast during a sustained rise but delay the return to ordinary levels after the peak. Both errors have a cost. A comparison confined to the rising part of a flood would overlook one of them.

A record of the decision should include the tolerance for simulation error, the predictive failures considered unacceptable and the assumptions examined in sensitivity checks. If reasonable priors lead to opposite decisions on the same evening, further iterations alone will not resolve the disagreement.

## Repeated use of the validation period
{: #repeated-search-and-validation}

A single week can enter an analysis several times. The first inspection suggests a change in persistence. The next comparison helps choose the prior on persistence. By the time the final version is scored, its specification already reflects the week’s unusual rise. A score computed on that week is liable to overstate performance on later floods.

| Record | Finding or decision | Role in the analysis |
| --- | --- | --- |
| First high-water week | The model missed a run of high readings. | Motivated a change in persistence. |
| Replay of the same week | Compare run lengths under the two fits. | Check the proposed explanation. |
| Later dates set aside in advance | Score each one-day forecast as issued. | Evaluate the rule chosen earlier. |

Refitting the parameters each evening during the final period is appropriate when that is the forecast rule under evaluation. Choosing a new structure after each miss defines a different procedure. An evaluation of that procedure would also need to specify how the structure changes.

For a short archive containing only one major flood, there may be no second event on which to evaluate the revision. In that case the replay can document how the model responds to a sustained rise. Its performance on the next flood remains an open question.

## Reconstructing a forecast from the report
{: #reporting-the-workflow}

A reader reconstructing Monday’s forecast needs to know which gauge supplied the last observation and when the reading arrived. An archive indexed only by measurement date can include later corrections or readings transmitted after the evening deadline.

- Identify the forecast target, origin, input snapshot and preprocessing rules, including exclusions and late observations.
- Record the model, priors and computational settings in effect on that date, together with the numerical and predictive checks that supported their use.
- Report paired score differences and their uncertainty on the evaluation dates, along with any sensitivity to assumptions the available data cannot resolve.

The forecast origin and last available reading belong in the figure caption. A graph of fitted and observed levels can be easy to misread once separated from the paragraph describing the held-out period.

## Code, data and run history
{: #versioning-and-reproducibility}

A reproducible forecast record includes the repository commit, data snapshot, random seeds, software versions and the command that produced the forecast. For a fit that runs overnight, a log and a saved intermediate state can also show whether the result was available before the morning deadline.

When data access permits, keep the inputs to the original calculation alongside those for the revision. Rerunning the old code on both snapshots separates the effect of correcting the data from that of changing the forecast model.

<div id="final-audit"></div>

A final check is to reproduce one point on the forecast graph from the saved record. If a later correction to Monday’s reading appears in the input, the replay and the issued forecast can disagree even when the fitting code has remained unchanged.

Mark the missed peak and the revision date on the figure. The first explains the change in the model. The weeks after the revision show how the chosen rule performed as the readings arrived.

## References

- Gelman, A., Vehtari, A., Simpson, D., et al. "Bayesian workflow." [arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Vehtari, A., Simpson, D., Gelman, A., Yao, Y., and Gabry, J. "Pareto smoothed importance sampling." [Journal of Machine Learning Research](https://www.jmlr.org/papers/v25/19-556.html).
