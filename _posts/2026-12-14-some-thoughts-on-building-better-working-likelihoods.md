---
layout: post
published: true
title: "Some Thoughts on Building Better Working Likelihoods"
date: 2026-12-14
updated: 2026-12-15
last_modified_at: 2026-12-15
permalink: /2026/12/14/some-thoughts-on-building-better-working-likelihoods/
author: "Antonio de León"
theme: Working likelihoods
compact_header: true
tags: [quantile-regression, working-likelihoods, statistical-inference]
description: "The 90th percentile of a fitted distribution can miss the 90th percentile of the population, even in a very large sample."
excerpt: "With an intercept alone, adding the sample quantile of the residuals returns the sample quantile of the observations."
math: true
---

A statistician fits a normal distribution by maximum likelihood to estimate a population median. The fitted median is the sample mean.

For independent observations from a population with a finite mean, that estimate converges to the population mean. If the mean and median differ, the estimate can be very precise and still miss the median.

The location parameter is still the median of every normal distribution. Maximum likelihood chooses that location by averaging the observations. A similar gap between the meaning of a parameter and the way it is estimated can arise when a working likelihood for quantile regression gains a shape parameter.

## The estimating equation for a quantile
{: #why-id-use-a-model-i-dont-believe}

A *working likelihood* can be attractive because of the estimating equation it supplies, even when its distribution gives a poor account of the observations.

Consider a forecast of the 90th percentile of tomorrow’s electricity price. Low prices might follow quite a different distribution from the one implied by the asymmetric Laplace model (AL). The argument for using the AL here rests on how a price below the forecast enters the fit.

With just an intercept and a common scale, maximizing the AL likelihood over the location is equivalent to minimizing the sum of check losses. At the 90th percentile, moving the fitted line up a little saves nine times as much per observation above the line as it costs per observation below it. The balance occurs when roughly nine observations are below for every one above, allowing for ties.

Now double the distance from the largest observation to the line. Its loss doubles. The saving from raising the line by one cent stays the same.

That insensitivity to distance explains why the population optimum is the desired quantile across a wide range of distributions. In regression, the same argument works conditionally when the regression function can represent the true conditional quantile. A straight line can still be a poor estimate of a curved quantile function.

More generally, let $$T(G)$$ denote the feature of interest in a population with distribution $$G$$. The population minimizer of the expected loss under $$G$$ is

$$
a^*(G) = \arg\min_a\; \mathbb E_G[L(Y,a)].
$$

A *strictly consistent loss* has a unique minimizer $$a^*(G)=T(G)$$ for every distribution in the class of interest. [Gneiting](https://arxiv.org/abs/0912.0902) describes it for point forecasts. [Dimitriadis, Fissler and Ziegel](https://doi.org/10.1093/biomet/asad026) connect it to the choice of estimation criterion in regression.

## The exAL shape parameter
{: #one-extra-shape-parameter}

An AL density fitted at the 90th percentile also has its mode there. For electricity prices this can be a peculiar restriction. It places the highest density at a price exceeded on only one day in ten.

[Yan, Zheng and Kottas](https://doi.org/10.1214/25-BA1507) give the density more freedom. Their quantile-fixed generalized asymmetric Laplace distribution, denoted here by exAL, allows the peak to move while keeping the location parameter at the chosen quantile. The AL is a special case.

Let $$F^*$$ be the best-fitting member of the extended family in the population, with location $$\mu^*$$. For a continuous population distribution $$G$$, consider two equalities.

$$
\begin{aligned}
F^*(\mu^*)&=\tau \quad\text{and}\\
G(\mu^*)&=\tau.
\end{aligned}
$$

The first holds by construction. The second concerns the frequency with which an observation from the population falls below $$\mu^*$$. As with the Gaussian median, a statement about the fitted distribution alone settles only the first equality.

With a nonzero shape parameter, the contribution of an observation to the exAL location update can depend on how far it is from the fitted quantile. The counting argument no longer settles where the fit will land.

Because the larger family contains the smaller one, its best achievable expected log likelihood can only improve or stay the same. **There is no corresponding ordering of the errors in their fitted quantiles.**

[White’s work on misspecified likelihoods](https://doi.org/10.2307/1912526) explains what the likelihood optimizes in the population. [Komunjer](https://doi.org/10.1016/j.jeconom.2004.08.010) asks the more specific question of which likelihood criteria consistently estimate conditional quantiles under her assumptions.

Under correct specification the two distributions agree. They can also differ in many respects and share the same quantile. When the fit estimates scale and shape alongside location, any claim about the direction or magnitude of bias requires an examination of their joint optimum.

## What’s left after correcting the intercept?

Consider an intercept-only fit with location $$\widehat\mu$$. A simple correction adds the empirical $$\tau$$-quantile of the residuals to the fitted location. When both steps use the same observations, translation equivariance of the sample quantile gives

$$
\begin{aligned}
&\widehat\mu + \widehat Q_\tau(Y-\widehat\mu)\\
&\qquad= \widehat Q_\tau(Y).
\end{aligned}
$$

The first fit has disappeared.

Two analysts could fit quite different distributions to the same sample and report identical corrected quantiles. Neither would need to fit a distribution to obtain that answer.

In a linear regression, a constant residual adjustment moves the line up or down and leaves the slope alone.

More generally, a common shift preserves the difference between the fitted quantiles at any two predictor values. Any gain in precision for that difference survives the correction. So does any bias.

## A common error in standardized units
{: #when-the-same-error-looks-different-on-different-days}

A five-dollar forecast error might be large on a quiet day and small on a volatile one. Suppose instead that the forecast falls short by half a local standard deviation on both days. If the standard deviation doubles on the volatile day, the required correction in dollars doubles too.

For a location–scale model, write

$$
\begin{aligned}
Y&=q_\tau(X)+s(X)U,\\
&s(X)>0,
\end{aligned}
$$

where $$U$$ has the same distribution at every $$X$$ and its $$\tau$$-quantile is zero. Suppose the fitted location differs from the truth by a common displacement $$d$$ in standardized units. Then

$$
m(x)-q_\tau(x)=s(x)d.
$$

With constant scale, the discrepancy looks like an intercept error. With varying scale, it can look like a regression effect. If scale increases linearly with a predictor, even the slope can be off.

This suggests estimating a shift from standardized residuals. With fitted locations $$\widehat m_i$$ and positive scales $$\widehat s_i$$, form

$$
\begin{aligned}
r_i&=\frac{y_i-\widehat m_i}{\widehat s_i},\\
\widehat q_\tau^c(x)&=\widehat m(x)+\widehat s(x)\widehat c.
\end{aligned}
$$

The units of check loss determine which residual quantile to use for $$\widehat c$$.

- In standardized units, check loss leads to the ordinary empirical quantile of the $$r_i$$.
- In dollars, it leads to their weighted quantile, with weights proportional to $$\widehat s_i$$.

The second choice follows because check loss scales linearly. A one-unit standardized error on a volatile day costs more dollars. This is closely related to the final residual regression in [Machado and Santos Silva’s *Quantiles via Moments*](https://doi.org/10.1016/j.jeconom.2019.04.009), although the initial fits differ.

Both choices restrict the adjustment to a single direction. If the standardized upper tail changes between weekdays and weekends, pooling all the residuals can conceal a persistent error in each group. Separate checks for weekdays and weekends require forecasts issued before the corresponding outcomes were known.

## Weighted quantile regression
{: #could-i-get-the-same-benefit-with-a-simpler-change}

Weighted quantile regression can use the same scale information. At a fixed predictor value, a positive weight depending only on the predictors multiplies the entire conditional objective by a constant and leaves its minimizer unchanged.

Weighting can therefore exploit differences in precision while retaining a correctly specified conditional quantile. When a straight line approximates a curve, changing the weights can change which line fits best.

[Newey and Powell](https://ideas.repec.org/a/cup/etheor/v6y1990i03p295-317_00.html) relate efficient estimation to the conditional density at the target quantile. In a common location–scale family with a positive density there, that density is proportional to the inverse scale.

Scale appears in the numerator for the dollar correction because a standardized error on a volatile day costs more dollars. It appears in the denominator in the efficiency calculation because a more dispersed response places less density near the target quantile in this family.

An improvement over ordinary quantile regression alone would leave the contribution of the extra shape parameter unclear. A comparison with weighted quantile regression gives both methods access to the scale information.

## Uncertainty after correction
{: #i-still-have-to-account-for-uncertainty}

For AL quantile regression there are [posterior consistency results under misspecification](https://doi.org/10.1214/13-BA817), yet the spread of the posterior can differ from the sampling variability of the estimator.

Under misspecification, the curvature of the likelihood and the variability of its score can imply different estimates of precision. [Kleijn and van der Vaart](https://doi.org/10.1214/12-EJS675) give a general Bayesian account of this problem. [Sriram](https://arxiv.org/abs/1502.06481) develops a sandwich adjustment for Bayesian quantile regression using the AL.

In the intercept-only example the first fit and the estimated shift use the same observations. Their sum is exactly the sample quantile and has its sampling variability. Treating the two terms as independent would miss the cancellation completely.

In regression, an analogous cancellation rarely simplifies the calculation. Uncertainty in the corrected estimate depends on how the procedure estimates scale and reuses residuals.

One option is to repeat the fit, scale estimation and correction together under common random weights. [Lyddon, Holmes and Walker](https://arxiv.org/abs/1709.07616) study weighted optimization under general losses. Time series require further attention to dependence and overlapping forecast horizons. Coverage for the conditional quantile and coverage for a future price require separate checks.

[A separate simulation]({{ '/2026/12/13/al-exal-quantile-calibration/' | relative_url }}) compares AL and exAL with and without a scale adjustment. Both fits have access to the same scale information.

<div id="a-note-to-myself"></div>

Two analysts fitting different working likelihoods to the same data can still disagree about a regression slope after adjusting their intercepts. With an intercept alone, the same observations and the same sample quantile convention, the two corrected estimates must agree.

What contribution did the initial likelihood fit make to the corrected estimate? In the intercept-only example, it was “nothing.”

## References

- Gneiting, T. (2011). Making and evaluating point forecasts. [Journal of the American Statistical Association](https://arxiv.org/abs/0912.0902).
- Dimitriadis, T., Fissler, T., and Ziegel, J. (2024). Characterizing M-estimators. [Biometrika](https://doi.org/10.1093/biomet/asad026).
- Yan, Y., Zheng, X., and Kottas, A. (2026). A new family of error distributions for Bayesian quantile regression. [Bayesian Analysis](https://doi.org/10.1214/25-BA1507).
- White, H. (1982). Maximum likelihood estimation of misspecified models. [Econometrica](https://doi.org/10.2307/1912526).
- Komunjer, I. (2005). Quasi-maximum likelihood estimation for conditional quantiles. [Journal of Econometrics](https://doi.org/10.1016/j.jeconom.2004.08.010).
- Machado, J. A. F., and Santos Silva, J. M. C. (2019). Quantiles via moments. [Journal of Econometrics](https://doi.org/10.1016/j.jeconom.2019.04.009).
- Newey, W. K., and Powell, J. L. (1990). Efficient estimation of linear and type I censored regression models under conditional quantile restrictions. [Econometric Theory](https://ideas.repec.org/a/cup/etheor/v6y1990i03p295-317_00.html).
- Sriram, K., Ramamoorthi, R. V., and Ghosh, P. (2013). Posterior consistency of Bayesian quantile regression based on the misspecified asymmetric Laplace density. [Bayesian Analysis](https://doi.org/10.1214/13-BA817).
- Kleijn, B. J. K., and van der Vaart, A. W. (2012). The Bernstein-von Mises theorem under misspecification. [Electronic Journal of Statistics](https://doi.org/10.1214/12-EJS675).
- Sriram, K. (2015). A sandwich likelihood correction for Bayesian quantile regression based on the misspecified asymmetric Laplace density. [Statistics & Probability Letters](https://arxiv.org/abs/1502.06481).
- Lyddon, S. P., Holmes, C. C., and Walker, S. G. (2019). General Bayesian updating and the loss-likelihood bootstrap. [Biometrika](https://arxiv.org/abs/1709.07616).
