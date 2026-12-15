---
layout: post
published: true
title: "Checking quantile forecasts across levels and horizons"
date: 2025-12-04
updated: 2026-12-14
last_modified_at: 2026-12-14
compact_header: true
theme: Forecast evaluation
tags: [forecasting, quantile-regression, calibration, scoring-rules]
description: "A forecast comparison starts with the dates, observations and probability levels that the competing methods have in common."
excerpt: "How can nine observations in ten fall below the forecast when neither horizon is calibrated?"
math: true
---

Suppose eight in ten observations fall below tomorrow’s predicted 90th percentile, and ten in ten fall below the forecast a week ahead. Give the two horizons equal numbers of observations and the combined fraction is exactly 90%. I’d be uneasy using either forecast without looking at more cases.

That example illustrates cancellation. In the calculation below I introduce a different error deliberately. I move every quantile up by 0.6 local standard deviations. The simulated Gaussian distributions give me the correct answers, so I can check which parts of the evaluation detect the shift.

## Define an evaluation row

Here is one possible daily record. The values are illustrative and use a common response unit.

| Issued | Lead | Target | Level | Forecast A | Forecast B | Observed |
| --- | --- | --- | --- | --- | --- | --- |
| Monday | 2 days | Wednesday | 0.90 | 12 | 15 | 11 |

Both forecasts lie above the observation. An indicator records a one for each of them. Check loss will charge the second forecast more for the extra distance.

I’d join the forecasts by issue time, lead, target time and quantile level before computing any averages. If one source missed the wettest week, the remaining cases may be easier. Report how many rows the join dropped and what happened during the missing period.

For a time series, random train-test shuffling usually does not reproduce the prediction task. Scaling, feature selection, tuning, and coefficient estimation must respect the information available at each origin. Rolling evaluation can incorporate newly observed responses, but that update rule must be the same one the application would permit. [The fixed-feature example]({{ '/2025/09/09/fixed-recurrent-quantile-features/' | relative_url }}) illustrates rolling one-step prediction, not a long forecast from a single origin.

## Use a score that matches the target

For a conditional quantile at level $$p$$, check loss is

$$
\rho_p(y-q)=(y-q)\{p-\mathbf{1}(y<q)\}.
$$

Lower is better. Under the usual regularity conditions, expected check loss is minimized by a true quantile at that level. An upper-quantile miss receives a different penalty from an error of the same size in the other direction. Squared error instead targets a conditional mean; it is not a replacement for this comparison.

```r
set.seed(1847)
levels <- c(0.1, 0.5, 0.9)
horizons <- 1:6
replicates <- 800L
h <- rep(horizons, each = replicates)
sigma <- sqrt(h)
y <- rnorm(length(h), sd = sigma)
correct <- outer(sigma, qnorm(levels))
biased <- correct + 0.6 * sigma
check <- function(u, p) u * (p - (u < 0))
score <- function(Q) {
  residual <- matrix(y, nrow(Q), ncol(Q)) - Q
  loss <- sweep(residual, 2, levels, function(u, p) check(u, p))
  list(loss = loss, coverage = colMeans(y <= Q),
       by_horizon = tapply(rowMeans(loss), h, mean))
}
good <- score(correct)
bad <- score(biased)
print(rbind(correct = good$coverage, biased = bad$coverage))
```

The simulated cases are independent, with response standard deviation increasing by horizon. The second forecast shifts every quantile upward by 0.6 standard deviations. Both distributions are specified without training. The resulting coverage and score differences illustrate the effect of this shift; they are not performance estimates for fitted research models.

## Coverage and accuracy answer different questions

The fraction of observations below the estimated $$p$$ quantile should be near $$p$$ in a calibrated sequence. But aggregate agreement can conceal errors that cancel across seasons, regimes, groups, or horizons. A forecast that ignores useful covariates can also be marginally calibrated while being uninformative conditionally.

For that reason, inspect coverage by conditions relevant to the task, together with scores that account for error magnitude. In real rolling-origin evaluations, overlapping horizons create dependence. Binomial error bars assuming independent rows can be misleading. Uncertainty estimates need to reflect the sampling and dependence structure, for example through a justified block resampling design.

```r
figure_dir <- Sys.getenv("RESEARCH_BLOG_FIGURE_DIR", tempdir())
png(file.path(figure_dir, "checking-quantile-forecasts.png"),
    width = 1400, height = 800, res = 150)
par(mfrow = c(1, 2), mar = c(4, 4, 2, 1))
plot(levels, good$coverage, type = "b", pch = 16, col = "#25734A",
     xlim = c(0, 1), ylim = c(0, 1),
     xlab = "Nominal quantile level", ylab = "Fraction below forecast")
abline(0, 1, lty = 3, col = "#65737E")
lines(levels, bad$coverage, type = "b", pch = 17, col = "#176A94")
legend("topleft", c("Correct distribution", "Upward shift"),
       col = c("#25734A", "#176A94"), pch = c(16, 17), bty = "n", cex = 0.8)
plot(horizons, good$by_horizon, type = "b", pch = 16, col = "#25734A",
     ylim = range(good$by_horizon, bad$by_horizon),
     xlab = "Forecast horizon", ylab = "Mean check loss across three levels")
lines(horizons, bad$by_horizon, type = "b", pch = 17, col = "#176A94")
dev.off()
```

<figure>
  <a href="{{ '/public/images/blog/checking-quantile-forecasts.png' | relative_url }}"><img src="{{ '/public/images/blog/checking-quantile-forecasts.png' | relative_url }}" alt="Calibration fractions for correct and shifted Gaussian quantiles, and their mean check losses at six horizons." width="1400" height="800" loading="lazy"></a>
  <figcaption>Compare the two forecasts within each horizon. The diagonal marks calibration. In these independent simulations the response spread grows with lead time, so even the correct quantile can incur larger losses later.</figcaption>
</figure>

## Check ordering before interpreting a quantile curve

Quantiles must be nondecreasing in their probability level. Separately estimated regressions can cross. On an equally spaced grid, sorting each forecast vector provides a discrete rearrangement. Keep the original crossing diagnostic and apply the same stated reporting rule to all methods.

```r
crossed <- rbind(c(-1, 0.4, 0.2), c(-0.5, 0, 1))
has_crossing <- apply(crossed, 1, function(z) any(diff(z) < 0))
rearranged <- t(apply(crossed, 1, sort))
stopifnot(identical(has_crossing, c(TRUE, FALSE)),
          all(apply(rearranged, 1, function(z) all(diff(z) >= 0))))
```

Sorting is not joint Bayesian estimation. It does not create posterior dependence between independently fitted levels, repair an incorrect uncertainty calculation, or prove calibration. For irregular probability grids, an unweighted sort is not the corresponding probability-weighted rearrangement. A finite set of ordered quantiles also leaves interpolation and tail behavior unspecified.

## Finite-grid scores and CRPS

For a distribution with quantile function $$Q$$ and finite first moment,

$$
\operatorname{CRPS}(F,y)=2\int_0^1\rho_p\{y-Q(p)\}\,dp.
$$

A prespecified positively weighted sum over selected levels scores a finite quantile vector. Approximating full-distribution CRPS additionally requires a probability-grid integration rule and adequate tail resolution. The dense midpoint-grid calculation below is checked against the standard-normal closed form, which supplies an independent numerical reference for the approximation.

```r
grid <- (seq_len(20000L) - 0.5) / 20000L
observation <- 0.7
approx_crps <- 2 * mean(check(observation - qnorm(grid), grid))
exact_crps <- observation * (2 * pnorm(observation) - 1) +
  2 * dnorm(observation) - 1 / sqrt(pi)
residual <- matrix(y, nrow(correct), ncol(correct)) - correct
independent <- sweep(residual, 2, levels, function(u, p)
  ifelse(u >= 0, p * u, (1 - p) * -u))
stopifnot(max(abs(independent - good$loss)) < 1e-12,
          abs(approx_crps - exact_crps) < 1e-4,
          identical(dim(good$loss), c(4800L, 3L)),
          all(is.finite(bad$by_horizon)))
print(c(approx_crps = approx_crps, exact_crps = exact_crps))
example_verified <- TRUE
```

Specify the levels, weights, horizon aggregation, and missing-data rule before final evaluation. Report horizon-specific differences where averaging would obscure systematic errors. Interpret score differences alongside their uncertainty and the number of evaluated cases; a small estimated difference may provide insufficient evidence to distinguish the methods.

Marginal quantile scores do not assess the dependence structure of a future trajectory. Two forecasts can have identical quantiles at every horizon while assigning different probabilities to paths or events involving several times. If decisions depend on those features, evaluate the joint forecast as well as its horizon-specific marginals. State which predictive features each diagnostic assesses.

For the daily record above I can now evaluate Wednesday’s threshold. If the question is whether the river stays high on Tuesday **and** Wednesday, I need the probability of a joint event. Two separate daily quantiles leave that question open.

## References

- Gneiting, T., and Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. [JASA](https://doi.org/10.1198/016214506000001437).
- Chernozhukov, V., Fernandez-Val, I., and Galichon, A. (2010). Quantile and probability curves without crossing. [Econometrica](https://doi.org/10.3982/ECTA7880).
- De Leon, A., Prado, R., and Sanso, B. *Bayesian Quantile Deep Echo State Networks for Nonlinear Time Series*. [arXiv:2609.17579, version 1](https://arxiv.org/abs/2609.17579v1).
