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
excerpt: "If I correct the fitted quantile with the same observations, what part of the original fit am I still using?"
math: true
---

Suppose I tell you I’m estimating a population median. I fit a normal distribution by maximum likelihood and report the median of the fitted distribution.

I’ve just reported the sample mean.

Every normal distribution has its median at its location parameter. I used that fact correctly. I also used a fitting procedure that, given enough data from a skewed population with a finite mean, can locate the wrong median very precisely.

I find this example worth keeping in mind whenever I’m tempted to improve a working likelihood by adding a parameter.

## Why I’d use a model I don’t believe

Sometimes I choose a likelihood for the estimating equation it gives me. That’s what I mean here by a *working likelihood*. I may have very little reason to believe that the observations actually follow that distribution.

Take the asymmetric Laplace distribution (AL). Suppose I’m interested in a high conditional quantile of tomorrow’s electricity price. I might be quite skeptical of what the AL says about the rest of the price distribution, particularly the lower tail. I can still give a good reason for using it.

With just an intercept and a common scale, maximizing the AL likelihood over the location is equivalent to minimizing the sum of check losses. At the 90th percentile, moving the fitted line up a little saves nine times as much per observation above the line as it costs per observation below it. The balance occurs when roughly nine observations are below for every one above, allowing for ties.

Move the largest observation much farther up. Its loss increases, but its vote on which way to move the line stays the same.

That last detail is what I’d like to preserve. It explains why the population optimum is the desired quantile across a wide range of distributions. In regression, the same argument works conditionally when the regression function can represent the true conditional quantile. A straight line can still be a poor estimate of a curved quantile function.

There’s a general way to check this. Write down the feature of the population I want, say $$T(G)$$ for a distribution $$G$$. Then ask which value minimizes the expected loss if the observations really come from $$G$$.

$$
a^*(G) = \arg\min_a\; \mathbb E_G[L(Y,a)].
$$

For a unique target, I want $$a^*(G)=T(G)$$ throughout the class of distributions I care about. This is the idea behind a *strictly consistent loss*. [Gneiting](https://arxiv.org/abs/0912.0902) describes it for point forecasts. [Dimitriadis, Fissler and Ziegel](https://doi.org/10.1093/biomet/asad026) connect it to the choice of estimation criterion in regression.

It gives me a useful question to ask before changing a model. Which part of the old fitting procedure made that equality hold?

## One extra shape parameter

The AL has a peculiar restriction. If I use it to estimate the 90th percentile, I also put the peak of the density at the 90th percentile. For many price distributions, I’d have a hard time defending that picture.

[Yan, Zheng and Kottas](https://doi.org/10.1214/25-BA1507) give the density more freedom. Their quantile-fixed generalized asymmetric Laplace distribution, which I’ll call exAL here, allows the peak to move while keeping the location parameter at the chosen quantile. The AL is a special case.

That sounds like an easy improvement. I get to keep the interpretation of the parameter and drop a restriction I didn’t like.

Now let $$F^*$$ be the best-fitting member of the extended family in the population, and let $$\mu^*$$ be its location. I know the first equality below by construction. The second is the one I need.

$$
\begin{aligned}
F^*(\mu^*)&=\tau \quad\text{and}\\
G(\mu^*)&=\tau.
\end{aligned}
$$

The distinction is the same as in the example of the Gaussian median. One probability is calculated under my fitted model. The other describes how often an observation from the population falls below my estimate.

With a nonzero shape parameter, the contribution of an observation to the exAL location update can depend on how far it is from the fitted quantile. The counting argument no longer settles where the fit will land.

Here’s the part I find particularly easy to overlook. Because the larger family contains the smaller one, its best achievable expected log likelihood can only improve or stay the same. **There is no corresponding ordering of the errors in their fitted quantiles.**

[White’s work on misspecified likelihoods](https://doi.org/10.2307/1912526) explains what the likelihood optimizes in the population. [Komunjer](https://doi.org/10.1016/j.jeconom.2004.08.010) asks the more specific question of which likelihood criteria consistently estimate conditional quantiles under her assumptions.

I wouldn’t infer from this that every exAL fit needs a correction. Under correct specification, the two distributions above agree. They can also disagree in many respects and happen to share a quantile. If I estimate scale and shape along with location, I need to examine their joint optimum before claiming a particular bias.

## What’s left after correcting the intercept?

Suppose I fit a location $$\widehat\mu$$, take the residuals, and add their empirical $$\tau$$-quantile back to my estimate. If I use the same observations twice and a translation-equivariant sample quantile, I get

$$
\begin{aligned}
&\widehat\mu + \widehat Q_\tau(Y-\widehat\mu)\\
&\qquad= \widehat Q_\tau(Y).
\end{aligned}
$$

The first fit has disappeared.

I could spend a week improving the likelihood, estimating its shape parameter and checking convergence. This particular correction would still return the sample quantile I could have computed on Monday morning.

In a regression I still have the slopes. A constant residual adjustment moves the fitted line up or down and leaves the slope alone. That makes me much more interested in how I estimated the slope than in where the original line crossed the axis.

More generally, I can pick any two predictor values and subtract their fitted quantiles. I get exactly the same difference before and after a common shift. If the new likelihood estimated that difference more precisely, I get to keep the improvement. I also get to keep any error in it.

## When the same error looks different on different days

A five-dollar error might be large on a quiet day and small on a volatile one. Now suppose my forecast misses by half a local standard deviation on both kinds of days. If the standard deviation doubles on volatile days, so does the correction I need in dollars. A common shift can’t do both jobs.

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

Which residual quantile should I use for $$\widehat c$$? It depends on the units in which I care about errors.

- If I measure check loss in standardized units, I take the ordinary empirical quantile of the $$r_i$$.
- If I measure check loss in dollars, I take their weighted quantile, with weights proportional to $$\widehat s_i$$.

The second choice follows because check loss scales linearly. A one-unit standardized error on a volatile day costs more dollars. This is closely related to the final residual regression in [Machado and Santos Silva’s *Quantiles via Moments*](https://doi.org/10.1016/j.jeconom.2019.04.009), although the initial fits differ.

Both choices restrict the adjustment to a single direction. If the standardized upper tail changes between weekdays and weekends, pooling all the residuals can conceal a persistent error in each group. I’d check those groups separately on forecasts made before the outcomes were known.

## Could I get the same benefit with a simpler change?

There’s a useful competitor here. Keep the original check loss and give observations positive weights that depend only on the predictors. At any fixed predictor value, multiplying the entire conditional objective by a positive number leaves its minimizer alone.

This lets me use information about changing precision while retaining the quantile target, provided the conditional quantile is correctly specified. If I’m fitting a straight line to a curve, changing weights can change which straight line I get.

[Newey and Powell](https://ideas.repec.org/a/cup/etheor/v6y1990i03p295-317_00.html) show why the conditional density at the target quantile matters for efficient estimation. In a common location–scale family with a positive density there, that density is proportional to the inverse scale.

It may seem odd that scale appears in the numerator for the dollar correction and in the denominator for efficient regression. The two calculations answer different questions. One asks how much a standardized shift costs in dollars. The other asks how much information an observation carries about the regression coefficients.

If a corrected exAL fit beats ordinary quantile regression, I’d want to see it compared with a weighted quantile regression that had access to the same scale information. Otherwise I wouldn’t know how much credit to give the extra shape parameter.

## I still have to account for uncertainty

I can estimate the right quantile and report a poor interval for it. The AL itself is a good example. There are [posterior consistency results under misspecification](https://doi.org/10.1214/13-BA817), yet the spread of the posterior can differ from the sampling variability of the estimator.

Under misspecification, the curvature of the likelihood and the variability of its score can tell different stories about precision. [Kleijn and van der Vaart](https://doi.org/10.1214/12-EJS675) give a general Bayesian account of this problem. [Sriram](https://arxiv.org/abs/1502.06481) develops a sandwich adjustment for Bayesian quantile regression using the AL.

I find the intercept calculation useful here too. The first fit and the estimated shift use the same observations. Add them together and I have exactly the sample quantile, so the sampling variability has to be that of the sample quantile. Treating the two estimates as independent would miss the cancellation completely.

In a regression I don’t usually have an identity that does the accounting for me. I want the uncertainty of the whole calculation, including the scale I estimated and the residuals I reused.

One option is to repeat the fit, scale estimation and correction together under common random weights. [Lyddon, Holmes and Walker](https://arxiv.org/abs/1709.07616) give a useful starting point for understanding weighted optimization under general losses. For time series I’d also need to account for dependence and overlapping forecast horizons. I’d check coverage for the conditional quantile separately from coverage for a future price.

I worked through the comparison with and without a scale adjustment in [a separate simulation]({{ '/2026/12/13/al-exal-quantile-calibration/' | relative_url }}). The comparison I care most about gives both fits the same opportunity to use the scale information.

## A note to myself

When I add a parameter to a working likelihood, I want to be able to finish three sentences.

1. The old procedure estimated the quantity I cared about because …
2. After the correction, the part of the new fit I’m still using is …
3. A simpler estimator with access to the same information would be …

For the exAL example, my answers are the balance of observations on either side, the fitted regression structure that survives the adjustment, and a suitably weighted quantile regression.

The second answer is the one I’d write down first. In the intercept-only example, it was “nothing.”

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
