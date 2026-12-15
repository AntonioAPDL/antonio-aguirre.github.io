---
layout: post
published: true
title: "Energy scores for Gaussian forecasts: what is closed form and what is not"
date: 2025-02-12
updated: 2026-12-14
last_modified_at: 2026-12-14
compact_header: true
theme: Probabilistic forecasting
tags: [forecasting, scoring-rules, gaussian-models, r]
description: "The Gaussian energy score depends on distances measured in the original coordinates. A two-dimensional example shows where the spherical formula stops working."
excerpt: "Whitening simplifies the distribution. What happens to the distances in the energy score?"
math: true
---

I can whiten a Gaussian forecast in a few lines of R. The difficulty is that whitening changes the distances I’m about to score.

Take two independent coordinates with variances one and four, and put the observation at the forecast mean. For independent standard normals $$Z_1,Z_2$$ the squared distance from a draw to the observation is $$Z_1^2+4Z_2^2$$. After whitening, it’s $$Z_1^2+Z_2^2$$. No single multiplier undoes that change for every draw. A displacement along the second axis has become cheaper relative to one along the first.

That matters because the energy score uses distances twice.

For a forecast distribution $$P$$ on $$\mathbb R^d$$ and an observation $$y$$, the energy score with Euclidean distance is

$$
\operatorname{ES}(P,y)
=
\mathbb E_P\|X-y\|_2
-
\frac{1}{2}\mathbb E_P\|X-X'\|_2,
$$

where $$X$$ and $$X'$$ are independent draws from $$P$$. Smaller values are better. The usual power-score family requires the corresponding moment condition; for the Euclidean version above, finite first moments are enough.

## The Gaussian problem

Let $$X \sim N_d(\mu,\Sigma)$$. The two terms in the score are expectations of Euclidean norms:

$$
\mathbb E\|X-y\|_2
\quad\text{and}\quad
\mathbb E\|X-X'\|_2.
$$

The second term is another Gaussian norm because $$X-X' \sim N_d(0,2\Sigma)$$. The difficulty is therefore the same in both terms: compute $$\mathbb E\sqrt{Z^\top Z}$$ for $$Z \sim N_d(m,\Sigma)$$.

An orthogonal rotation preserves the distance. In the eigenbasis of the covariance matrix the squared norm is a sum of independent squared Gaussian coordinates. Their variances are the eigenvalues. The question is whether I can take one common scale outside the square root.

## Spherical covariance

When $$\Sigma=\sigma^2I_d$$, the noncentral-chi representation is valid. In that case $$\|X-y\|_2/\sigma$$ has noncentrality $$\|\mu-y\|_2/\sigma$$, and $$\|X-X'\|_2/(\sqrt{2}\sigma)$$ is central chi. The closed form can be evaluated through the mean of a noncentral-chi variate, using special functions.

Two equal eigenvalues in the opening example would let me do exactly that. With eigenvalues one and four I have a weighted sum of squares. I’ll keep both weights and compute a one-dimensional integral instead.

## Integral for general covariance

For general positive-definite $$\Sigma$$, use the Laplace transform of

$$
Q = Z^\top Z.
$$

For $$Z \sim N_d(m,\Sigma)$$,

$$
\mathcal L_Q(t)
=
\det(I+2t\Sigma)^{-1/2}
\exp\left\{
-t m^\top(I+2t\Sigma)^{-1}m
\right\}.
$$

Then

$$
\mathbb E\sqrt Q
=
\frac{1}{2\sqrt\pi}
\int_0^\infty
\{1-\mathcal L_Q(t)\}t^{-3/2}\,dt.
$$

This representation reduces each Gaussian norm expectation to a one-dimensional numerical integral and applies to arbitrary positive-definite covariance matrices. It retains the full covariance structure through the determinant and quadratic term. Numerical evaluation requires checks near both integration boundaries and against cases with known answers.

## Base R implementation

The following code uses only base R. It maps the semi-infinite integral to $$u\in(0,1)$$ through $$t=u/(1-u)$$.

```r
norm_mean_quad <- function(mean, Sigma, rel.tol = 1e-8) {
  mean <- as.numeric(mean)
  Sigma <- as.matrix(Sigma)
  d <- length(mean)
  stopifnot(nrow(Sigma) == d, ncol(Sigma) == d)
  Sigma <- 0.5 * (Sigma + t(Sigma))
  if (min(eigen(Sigma, symmetric = TRUE, only.values = TRUE)$values) <= 0) {
    stop("Sigma must be positive definite")
  }

  laplace_q <- function(tval) {
    A <- diag(d) + 2 * tval * Sigma
    chol_A <- chol(A)
    log_det <- 2 * sum(log(diag(chol_A)))
    sol <- backsolve(chol_A, forwardsolve(t(chol_A), mean))
    exp(-0.5 * log_det - tval * sum(mean * sol))
  }

  integrand <- function(u) {
    vapply(u, function(ui) {
      if (ui <= 0 || ui >= 1) return(0)
      tval <- ui / (1 - ui)
      (1 - laplace_q(tval)) * tval^(-1.5) / (1 - ui)^2
    }, numeric(1))
  }

  integrate(integrand, lower = 0, upper = 1, rel.tol = rel.tol,
            subdivisions = 1000)$value / (2 * sqrt(pi))
}

gaussian_energy_score <- function(mu, Sigma, y, rel.tol = 1e-8) {
  mu <- as.numeric(mu)
  y <- as.numeric(y)
  Sigma <- as.matrix(Sigma)
  term1 <- norm_mean_quad(mu - y, Sigma, rel.tol = rel.tol)
  term2 <- norm_mean_quad(rep(0, length(mu)), 2 * Sigma, rel.tol = rel.tol)
  term1 - 0.5 * term2
}

energy_score_draws <- function(draws, y) {
  y <- as.numeric(y)
  draws <- as.matrix(draws)
  first <- mean(sqrt(rowSums((draws - matrix(y, nrow(draws), length(y), TRUE))^2)))
  pair_index <- sample.int(nrow(draws), nrow(draws), replace = TRUE)
  second <- mean(sqrt(rowSums((draws - draws[pair_index, , drop = FALSE])^2)))
  first - 0.5 * second
}
```

The draw-based estimator applies to forecast distributions from which independent samples can be obtained. The integral provides an alternative for Gaussian forecasts of moderate dimension. In higher dimensions, compare its numerical cost with direct simulation or methods designed for Gaussian quadratic forms, using the same covariance convention and response units.

Two numerical checks are needed. First, symmetrize the covariance matrix to remove small floating-point asymmetries, then check positive definiteness; symmetrization does not correct an invalid covariance matrix. Second, the quadrature formula contains the difference $$1-\mathcal L_Q(t)$$, which is small near zero. Check integration tolerances against simulation on representative cases, including covariance matrices with substantially different eigenvalues.

Monte Carlo estimation provides an independent comparison for the integral. Account for simulation error when interpreting a difference between the two estimates. Computing all draw pairs can be expensive; the random-pair calculation above avoids that quadratic cost. If disagreement exceeds Monte Carlo uncertainty, check covariance scaling, vector dimensions, and whether the draws represent the intended response distribution.

## Checks

For a one-dimensional normal forecast at its mean, the energy score equals the Gaussian CRPS:

$$
\operatorname{CRPS}\{N(\mu,\sigma^2),\mu\}
=
\sigma\left(\sqrt{\frac{2}{\pi}}-\frac{1}{\sqrt{\pi}}\right).
$$

The identity checks both the scale and the factor of one half in the second energy-score term. It can be tested at several positive standard deviations, alongside the general-covariance simulation comparison, before applying the implementation to forecast outputs.

```r
set.seed(1)
sigma <- 1.7
quad_1d <- gaussian_energy_score(0, matrix(sigma^2), 0)
crps_mean <- sigma * (sqrt(2 / pi) - 1 / sqrt(pi))
stopifnot(abs(quad_1d - crps_mean) < 1e-7)

mu <- c(0.5, -0.3)
Sigma <- matrix(c(1.2, 0.4, 0.4, 0.8), 2, 2)
y <- c(0.1, 0.2)
score_quad <- gaussian_energy_score(mu, Sigma, y)
stopifnot(is.finite(score_quad))
```

## Dependence sensitivity

The energy score is proper, but in higher dimensions it may be less sensitive to dependence misspecification than analysts expect. Forecasts with different covariance structures can have similar Euclidean-distance behavior. For multivariate forecasting problems where dependence matters, the energy score should often be paired with variogram scores, marginal calibration checks, rank histograms, event-specific scores, or summaries tied to the decision problem.

I’d start debugging with the univariate calculation above. If doubling the standard deviation at the mean fails to double the score, there’s little point in tuning the tolerance of the multivariate integral. Once that test passes, the unequal-variance example is the one I want next. A calculation that silently replaces the covariance by a common scale can pass every spherical check.

In a forecast comparison I’d keep the distance convention fixed across forecasts. A common rescaling chosen in advance can make sense when the coordinates use different units. Whitening each forecast by its own covariance would let each forecaster decide how expensive its own errors are.

## References

- Gneiting, T. and Raftery, A. E. "Strictly proper scoring rules, prediction, and estimation." [Journal of the American Statistical Association](https://doi.org/10.1198/016214506000001437).
- Scheuerer, M. and Hamill, T. M. "Variogram-based proper scoring rules for probabilistic forecasts of multivariate quantities." [Monthly Weather Review](https://doi.org/10.1175/MWR-D-14-00269.1).
