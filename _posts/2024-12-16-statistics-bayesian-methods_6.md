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
description: "The day a forecast fails can teach me how to revise it. That changes what the same day can tell me about the revision."
excerpt: "A short revision history makes it possible to tell which forecasts were genuinely prospective."
math: true
---

Suppose I change my river model after looking at the week’s largest forecast error. I’d keep that week in the report. I’d also say exactly what I learned from it before choosing the next version.

If the new model had been in place on Monday, would it have anticipated the rise? I can replay the week with Monday’s data to answer that question about a particular model. The harder question is whether I would have chosen that model on Monday. I already know the answer in this example.

## Different working modes

When I’m trying to understand an unexpected rise, I may be quite happy to fit a short stretch of the record with a rough approximation. I wouldn’t quote a tail probability from that fit without checking the approximation in the tail. The same calculation can be adequate for deciding what to try next and inadequate for the number that goes into a report.

A validation set consulted repeatedly during development contributes to model selection. Its results should not then be described as an untouched final evaluation. Similarly, an exploratory fit needs further computational checks before reporting, and selection from many alternatives should be disclosed. Specify the transition to final evaluation and which model choices are fixed at that stage.

## Practical stopping criteria

I consider a model ready to report when these conditions are met:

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

For example, here’s the short revision record I’d keep for the gauge.

| Record | What I learned or decided | Role in the analysis |
| --- | --- | --- |
| First high-water week | The model missed a run of high readings. | Motivated a change in persistence. |
| Replay of the same week | Compare run lengths under the two fits. | Check the proposed explanation. |
| Later dates set aside in advance | Score each one-day forecast as issued. | Evaluate the rule chosen earlier. |

I can refit the parameters each evening during the last period if that was the rule I set out to evaluate. Choosing a fresh model structure whenever a forecast misses would evaluate a different procedure. That could also be an interesting experiment if I specify how the changes are made.

When exploration and confirmation cannot be separated, describe how the data informed successive choices. State which conclusions are exploratory and which have independent predictive or confirmatory support. A transparent account of data reuse is necessary to interpret the reported evidence and any limitations of the final evaluation.

## Reporting the workflow

A report should describe the revisions that affected the target, model assumptions, computation, or interpretation. Minor exploratory variations need not all receive equal attention, but readers need enough information to reconstruct the main decisions. I include:

1. The target quantity or prediction task.
2. The data source, preprocessing, exclusions, and timing.
3. The model structure and assumptions governing the reported inference.
4. Prior or regularization choices and their observable implications.
5. Computational method, diagnostics, and remaining numerical limitations.
6. Simulation checks, posterior predictive checks, or calibration checks.
7. Predictive comparison design and uncertainty in score differences.
8. Sensitivity analyses for assumptions not identified by the data.
9. The final limitations and what would change the conclusion.

I’d put the forecast origin and last available reading directly in the figure caption. A plot of fitted and observed levels is easy to misread once it’s separated from the paragraph that explains which observations were held out.

## Versioning and reproducibility

Model results should be connected to code, data, and environment versions. At minimum, record a repository commit, data snapshot, random seeds, software versions, and the command or configuration used to generate results. For long-running jobs, save logs and intermediate artifacts. For public work, separate generated outputs from source code and document how the outputs were produced.

When a result changes, the run record should distinguish changes in data, code, dependencies, configuration, and model specification. Keep enough provenance to rerun the earlier calculation as well as the revised one, subject to any restrictions on the underlying data.

## Final audit

I’d try to reconstruct a single forecast from the report. Which reading was I predicting? Which instrument supplied it? When did that value become available? If I can recover the fitted distribution but can’t tell whether I used Wednesday’s reading to predict Tuesday, the most important part of the comparison is still missing.

If a missed peak led me to revise the model, I want that peak in the final figure. It explains why I made the change. I’d look to the following weeks for evidence about the next forecast.

## References

- Gelman, A., Vehtari, A., Simpson, D., et al. "Bayesian workflow." [arXiv:2011.01808](https://arxiv.org/abs/2011.01808).
- Vehtari, A., Simpson, D., Gelman, A., Yao, Y., and Gabry, J. "Pareto smoothed importance sampling." [Journal of Machine Learning Research](https://www.jmlr.org/papers/v25/19-556.html).
