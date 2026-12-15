---
layout: post
published: true
title: "Some Thoughts on Building Better Working Likelihoods"
date: 2026-12-14
updated: 2026-12-14
last_modified_at: 2026-12-14
permalink: /2026/12/14/some-thoughts-on-building-better-working-likelihoods/
author: "Antonio de León"
theme: Working likelihoods
compact_header: true
tags: [quantile-regression, working-likelihoods, statistical-inference]
description: "A Gaussian median, a quantile regression and a correction that makes the first fit disappear."
excerpt: "When the same observations supply both the fit and the residual correction, how much of the fit survives?"
math: true
---

Suppose a statistician estimates a population median by fitting a normal distribution by maximum likelihood and reporting the median of the fitted distribution.

The reported estimate is the sample mean.

Every normal distribution has its median at its location parameter. The difficulty arises when the population mean and median differ. With a finite mean and independent observations from that population, the estimate converges to the mean, however precisely the fitted median can be estimated.

What happens to this distinction when a working likelihood gains an extra parameter?

## Why the estimating equation matters
{: #why-id-use-a-model-i-dont-believe}

A likelihood sometimes earns its place in an analysis because of the estimating equation it supplies. In this sense it serves as a *working likelihood*. The distribution itself may give a poor account of the observations.

Consider a forecast of the 90th percentile of tomorrow’s electricity price. The asymmetric Laplace distribution (AL) may describe low prices rather poorly. What makes it useful for estimating a high quantile?

With just an intercept and a common scale, maximizing the AL likelihood over the location is equivalent to minimizing the sum of check losses. At the 90th percentile, moving the fitted line up a little saves nine times as much per observation above the line as it costs per observation below it. The balance occurs when roughly nine observations are below for every one above, allowing for ties.

Move the largest observation much farther up. Its loss increases, but its vote on which way to move the line stays the same.

That insensitivity to distance explains why the population optimum is the desired quantile across a wide range of distributions. In regression, the same argument works conditionally when the regression function can represent the true conditional quantile. A straight line can still be a poor estimate of a curved quantile function.

More generally, let $$T(G)$$ denote the feature of interest in a population with distribution $$G$$. Which value minimizes the expected loss under $$G$$?

$$
a^*(G) = \arg\min_a\; \mathbb E_G[L(Y,a)].
$$

A *strictly consistent loss* has a unique minimizer $$a^*(G)=T(G)$$ for every distribution in the class of interest. [Gneiting](https://arxiv.org/abs/0912.0902) describes it for point forecasts. [Dimitriadis, Fissler and Ziegel](https://doi.org/10.1093/biomet/asad026) connect it to the choice of estimation criterion in regression.

Which part of the AL fitting procedure makes that equality hold? And does it survive a change to the likelihood?

## One extra shape parameter

An AL density fitted at the 90th percentile also has its mode there. For electricity prices this can be a peculiar restriction. It places the highest density at a price exceeded on only one day in ten.

[Yan, Zheng and Kottas](https://doi.org/10.1214/25-BA1507) give the density more freedom. Their quantile-fixed generalized asymmetric Laplace distribution, denoted here by exAL, allows the peak to move while keeping the location parameter at the chosen quantile. The AL is a special case.

The extension preserves the interpretation of the location parameter. Does it also preserve the estimating property?

Let $$F^*$$ be the best-fitting member of the extended family in the population, with location $$\mu^*$$. For a continuous population distribution $$G$$, consider two equalities.

$$
\begin{aligned}
F^*(\mu^*)&=\tau \quad\text{and}\\
G(\mu^*)&=\tau.
\end{aligned}
$$

The first holds by construction. The second concerns the frequency with which an observation from the population falls below $$\mu^*$$. As in the Gaussian median example, the fitted distribution alone can settle only the first question.

With a nonzero shape parameter, the contribution of an observation to the exAL location update can depend on how far it is from the fitted quantile. The counting argument no longer settles where the fit will land.

Because the larger family contains the smaller one, its best achievable expected log likelihood can only improve or stay the same. **There is no corresponding ordering of the errors in their fitted quantiles.**

[White’s work on misspecified likelihoods](https://doi.org/10.2307/1912526) explains what the likelihood optimizes in the population. [Komunjer](https://doi.org/10.1016/j.jeconom.2004.08.010) asks the more specific question of which likelihood criteria consistently estimate conditional quantiles under her assumptions.

An exAL fit need not require a correction. Under correct specification the two distributions agree. They can also differ in many respects and share the same quantile. When the fit estimates scale and shape alongside location, any claim about the direction or magnitude of bias requires an examination of their joint optimum.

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

In a linear regression, a constant residual adjustment moves the line up or down and leaves the slope alone. The accuracy of the original slope estimate now matters a great deal.

More generally, the difference between fitted quantiles at any two predictor values survives a common shift. So does any improvement in the precision of that difference, along with any bias.

## When the same error looks different on different days

A five-dollar forecast error might be large on a quiet day and small on a volatile one. Suppose instead that the forecast falls short by half a local standard deviation on both days. If the standard deviation doubles on the volatile day, the required correction in dollars doubles too.

A simple location–scale model makes the condition behind that argument explicit. Write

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

Which residual quantile determines $$\widehat c$$? The answer depends on the units of the loss.

- In standardized units, check loss leads to the ordinary empirical quantile of the $$r_i$$.
- In dollars, it leads to their weighted quantile, with weights proportional to $$\widehat s_i$$.

The second choice follows because check loss scales linearly. A one-unit standardized error on a volatile day costs more dollars. This is closely related to the final residual regression in [Machado and Santos Silva’s *Quantiles via Moments*](https://doi.org/10.1016/j.jeconom.2019.04.009), although the initial fits differ.

Both choices restrict the adjustment to a single direction. If the standardized upper tail changes between weekdays and weekends, pooling all the residuals can conceal a persistent error in each group. Separate checks for weekdays and weekends require forecasts issued before the corresponding outcomes were known.

## Could a simpler change give the same benefit?
{: #could-i-get-the-same-benefit-with-a-simpler-change}

There’s a useful competitor here. Keep the original check loss and give observations positive weights that depend only on the predictors. At any fixed predictor value, multiplying the entire conditional objective by a positive number leaves its minimizer alone.

Weighting can therefore exploit differences in precision while retaining a correctly specified conditional quantile. When a straight line approximates a curve, changing the weights can change which line fits best.

[Newey and Powell](https://ideas.repec.org/a/cup/etheor/v6y1990i03p295-317_00.html) show why the conditional density at the target quantile matters for efficient estimation. In a common location–scale family with a positive density there, that density is proportional to the inverse scale.

It may seem odd that scale appears in the numerator for the dollar correction and in the denominator for efficient regression. The two calculations answer different questions. One asks how much a standardized shift costs in dollars. The other asks how much information an observation carries about the regression coefficients.

Suppose corrected exAL outperforms ordinary quantile regression. How much of the gain comes from the extra shape parameter? A weighted quantile regression with access to the same scale information provides a more informative comparison.

## Uncertainty after correction
{: #i-still-have-to-account-for-uncertainty}

Even a consistent estimator of a quantile can come with a poorly calibrated interval. The AL itself is a good example. There are [posterior consistency results under misspecification](https://doi.org/10.1214/13-BA817), yet the spread of the posterior can differ from the sampling variability of the estimator.

Under misspecification, the curvature of the likelihood and the variability of its score can tell different stories about precision. [Kleijn and van der Vaart](https://doi.org/10.1214/12-EJS675) give a general Bayesian account of this problem. [Sriram](https://arxiv.org/abs/1502.06481) develops a sandwich adjustment for Bayesian quantile regression using the AL.

In the intercept-only example the first fit and the estimated shift use the same observations. Their sum is exactly the sample quantile and has its sampling variability. Treating the two terms as independent would miss the cancellation completely.

In regression, an analogous cancellation rarely simplifies the calculation. Uncertainty in the corrected estimate depends on how the procedure estimates scale and reuses residuals.

One option is to repeat the fit, scale estimation and correction together under common random weights. [Lyddon, Holmes and Walker](https://arxiv.org/abs/1709.07616) give a useful starting point for understanding weighted optimization under general losses. Time series require further attention to dependence and overlapping forecast horizons. Coverage for the conditional quantile and coverage for a future price require separate checks.

[A separate simulation]({{ '/2026/12/13/al-exal-quantile-calibration/' | relative_url }}) compares AL and exAL with and without a scale adjustment. Both fits have access to the same scale information.

## Three questions for a proposed extension
{: #a-note-to-myself}

1. What property of the original procedure identifies the target?
2. Which part of the new fit survives the correction?
3. What simpler estimator could use the same information?

For the AL, the balance of observations on either side identifies the quantile. A common residual shift preserves the fitted differences across predictor values. A suitably weighted quantile regression supplies the simpler comparison.

The answer to the second question can save considerable work. In the intercept-only example, it was “nothing.”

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
