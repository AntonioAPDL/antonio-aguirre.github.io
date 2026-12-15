---
layout: post
published: true
title: "Iteration, stopping, and reporting"
date: 2024-12-19
updated: 2026-12-14
last_modified_at: 2026-12-14
theme: Bayesian workflow
tags: [bayesian-statistics, reproducibility, reporting]
series: "Bayesian workflow"
series_order: 6
description: "A missed flood peak can suggest a useful revision. What evidence remains for evaluating the revised forecast?"
excerpt: "A short revision history makes it possible to tell which forecasts were genuinely prospective."
math: true
---

Suppose a forecaster changes the river model after examining the week’s largest error. That week belongs in the report. It explains the choice of model, and it also places a limit on the evidence for the revision.

Would the revised model have anticipated the rise with the data available on Monday? Replaying the week can answer that question. Would the forecaster have chosen this model on Monday? In this example, the choice depended on what happened later.

## Different working modes

A rough approximation fitted to a few days of observations may be adequate for investigating an unexpected rise. Reporting a tail probability from that fit requires some evidence about the quality of the approximation in the tail. A calculation useful for deciding what to try next may still be too crude for the published forecast.

A validation set consulted repeatedly during development contributes to model selection. Its results should not then be described as an untouched final evaluation. Similarly, an exploratory fit needs further computational checks before reporting, and selection from many alternatives should be disclosed. Specify the transition to final evaluation and which model choices are fixed at that stage.

## Practical stopping criteria

The decision to stop depends on the intended use. For a forecast, the following conditions provide a starting point.

- The model answers the stated target at the required resolution.
- Major posterior or predictive summaries are stable under reasonable computational settings.
- Monte Carlo or optimization error is small relative to inferential uncertainty.
- Prior and posterior predictive checks do not reveal target-relevant failures.
- Predictive comparisons are designed for the intended future task.
- Conclusions are stable under plausible assumptions that the data cannot resolve.
- Additional complexity gives little practical improvement relative to cost and interpretability.

These criteria concern adequacy for a specified task, not the truth of the complete model. Record the tolerance used for numerical error, the predictive failures considered unacceptable, and the assumptions examined in sensitivity analysis. Readers can then assess the basis for stopping and the scope of the conclusions.

## Repeated search and validation

Every model revision uses information. If the same data are used repeatedly to choose transformations, priors, covariates, interactions, and diagnostics, the final performance estimate can be optimistic. This is not unique to Bayesian analysis. It is a general consequence of researcher degrees of freedom.

For the gauge, a short revision history might read as follows.

| Record | Finding or decision | Role in the analysis |
| --- | --- | --- |
| First high-water week | The model missed a run of high readings. | Motivated a change in persistence. |
| Replay of the same week | Compare run lengths under the two fits. | Check the proposed explanation. |
| Later dates set aside in advance | Score each one-day forecast as issued. | Evaluate the rule chosen earlier. |

Refitting the parameters each evening during the final period is appropriate when that is the forecast rule under evaluation. Choosing a new structure after each miss defines a different procedure. An evaluation of that procedure would also need to specify how the structure changes.

When exploration and confirmation cannot be separated, describe how the data informed successive choices. State which conclusions are exploratory and which have independent predictive or confirmatory support. A transparent account of data reuse is necessary to interpret the reported evidence and any limitations of the final evaluation.

## Reporting the workflow

A report can give most of its space to the changes that affected the conclusions. A reader trying to reconstruct the analysis needs the following information.

1. The target quantity or prediction task.
2. The data source, preprocessing, exclusions, and timing.
3. The model structure and assumptions governing the reported inference.
4. Prior or regularization choices and their observable implications.
5. Computational method, diagnostics, and remaining numerical limitations.
6. Simulation checks, posterior predictive checks, or calibration checks.
7. Predictive comparison design and uncertainty in score differences.
8. Sensitivity analyses for assumptions not identified by the data.
9. The final limitations and what would change the conclusion.

The forecast origin and last available reading belong in the figure caption. A graph of fitted and observed levels can be easy to misread once separated from the paragraph describing the held-out period.

## Versioning and reproducibility

Model results should be connected to code, data, and environment versions. At minimum, record a repository commit, data snapshot, random seeds, software versions, and the command or configuration used to generate results. For long-running jobs, save logs and intermediate artifacts. For public work, separate generated outputs from source code and document how the outputs were produced.

When a result changes, the run record should distinguish changes in data, code, dependencies, configuration, and model specification. Keep enough provenance to rerun the earlier calculation as well as the revised one, subject to any restrictions on the underlying data.

## Final audit

Can a reader reconstruct a single forecast from the report? Which reading did the model predict? Which instrument supplied it? When did the observation become available? Even a perfectly reproducible fitted distribution leaves the comparison ambiguous if the reader cannot tell whether Wednesday’s reading helped predict Tuesday’s.

The peak that motivated the change belongs in the final figure. It explains the revision. The evidence about the next forecast comes from the weeks that followed.

## References

- Gelman, A., Vehtari, A., Simpson, D., et al. "Bayesian workflow." [arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Vehtari, A., Simpson, D., Gelman, A., Yao, Y., and Gabry, J. "Pareto smoothed importance sampling." [Journal of Machine Learning Research](https://www.jmlr.org/papers/v25/19-556.html).
