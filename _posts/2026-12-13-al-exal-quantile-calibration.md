---
layout: post
published: true
title: "Right on average, wrong conditionally"
date: 2026-12-13
updated: 2026-12-13T17:35:20-08:00
last_modified_at: 2026-12-13T17:35:20-08:00
permalink: /2026/12/13/al-exal-quantile-calibration/
theme: Quantile calibration
tags: [quantile-regression, bayesian-inference, calibration, scoring-rules]
description: "Two fifth-percentile fits hit 5.09% on average. I checked which slopes were worth keeping and how uncertain their corrections were."
excerpt: "Two regressions hit 5.09% on average. I tried moving each line, checked the loss on fresh data, and found out when calibration becomes a refit."
image: /public/images/blog/al-exal-quantile-calibration/social.png
stylesheet: /public/css/al-exal-quantile-calibration.css
math: true
---

<div class="al-exal-note" markdown="1">

I would have been quite happy with 5.09%.

I was fitting fifth percentiles. If I used my fitted line to flag unusually low observations, I wanted about one flag in twenty. I tried the same correction in two simulations and got 5.09% both times, rounded to two decimal places.

Then I checked where the flags were coming from.

{% include al_exal_figure.html name="same-average" width="900" height="500" mobile_height="500" alt="Recentered exAL fits have nearly identical average hit rates. The conditional hit curve is close to 5 percent for Laplace errors with common scale, but rises sharply with the predictor for normal errors with varying scale." caption="At each predictor value, I averaged the fresh-observation hit probability across 400 training samples of size 500. The dotted horizontal line marks 5%. The matching marginal averages are a coincidence, not a property of the correction." %}

On the rising curve, that worked out to one flag in 89 observations at $$x=-1$$ and one in 11 at $$x=1$$. A single number had hidden most of what I wanted to know.

The **marginal hit rate** averages over the predictor. **Conditional calibration** asks whether the chance of a hit is 5% at each value of the predictor. In both experiments I'd moved the line up or down. In one of them I also needed to change its slope.

That left me with a practical question: **how much of the original exAL fit was worth keeping?** I knew the true slopes, so I could check the correction's cost on fresh observations. Then I wanted to know how uncertain the corrected fifth percentile was.

## What moving a line can fix

I used the extended asymmetric Laplace (exAL) distribution as a **working likelihood**. I wanted a good estimate of the fifth percentile. I was quite willing to be wrong about the rest of the density.

For each sample I fitted an exAL line by maximum likelihood and took the fifth percentile of its residuals. If that number was negative, I moved the line down. If it was positive, I moved it up.

$$
\begin{aligned}
e_i&=Y_i-\widehat q(X_i),\\
\widehat q^C(x)&=\widehat q(x)+\widehat Q_{.05}(e_1,\ldots,e_n).
\end{aligned}
$$

For a straight line that's equivalent to keeping the slope and estimating the intercept all over again. [Jurečková, Picek and Schindler (2020)](https://doi.org/10.21136/AM.2020.0295-19) discuss this separation in two-step regression quantiles, using rank-based slopes. Here I tried an exAL slope instead; their results do not establish its validity.

**With Laplace errors**, I generated $$Y=0.8X+\varepsilon$$ with the same independent error distribution everywhere. Moving one unit to the right raises the median, fifth percentile and every other percentile by 0.8. The mean fitted exAL slope was 0.800. Its intercept, though, was too high by 0.427 on average. After the shift the mean intercept error was −0.004. The fresh-data hit rate went from 7.74% to 5.09%.

**With varying normal noise**, I generated

$$
\begin{aligned}
Y&=0.8X+(1+0.4X)Z,\\
Z&\sim N(0,1),\quad Z\perp X.
\end{aligned}
$$

The median still rises by 0.8. The lower tail fans out as $$x$$ increases, so the fifth percentile rises more slowly. Its slope is

$$
0.8+0.4\,\Phi^{-1}(0.05)\approx0.142.
$$

The exAL fit gave me 0.543 on average. After the shift the mean intercept error was less than 0.001 in magnitude. I had a line that was almost exactly right at the origin and much too steep. That explains the rising curve.

I’d changed two things between those examples, the error distribution and the scale. So I went back to the normal runs with **constant** scale. At the same two predictor values the recentered hit rates were 5.01% and 4.99%. Letting the normal noise grow with $$x$$ took them to 1.13% and 8.83%. The true fifth percentile was a straight line in both cases.

## Why could the slope be so good?

In the Laplace runs the exAL slope had a root mean squared error of 0.076. Direct fifth-percentile regression gave 0.181. Out of 500 observations, I'd expect only 25 below the true fifth percentile. Direct regression uses all 500, but there's relatively little information near that threshold. If the whole distribution moves together, its densely populated middle can help me estimate how fast the tail moves.

To see what the two fits use, imagine paying 95 cents per unit when an observation falls below my proposed fifth percentile and five cents per unit when it falls above. For a residual $$u=y-q$$, this is **check loss**, the criterion behind [Koenker and Bassett’s quantile regression](https://doi.org/10.2307/1913643):

$$
\rho_\tau(u)=u\{\tau-\mathbf 1(u<0)\}.
$$

Raise the line a little. The bill goes up for observations below it and down for those above. At a fixed $$x$$, the expected change per unit is $$F_{Y\mid X=x}(q)-\tau$$ for continuous outcomes. The balance point is the conditional quantile. If I can only move the entire line, I balance the bill *on average*. That's why the residual correction can get the marginal rate right while leaving a trend.

The [asymmetric Laplace (AL) likelihood](https://doi.org/10.1016/S0167-7152(01)00124-9) gives exactly this fitting rule. Its negative log density, up to a constant, is $$\log\sigma+\rho_\tau(y-q)/\sigma$$. With a common working scale, even estimated, unpenalized AL maximum likelihood and direct quantile regression (QR) give the same coefficient minimizers. If the regression class contains the unique conditional quantile and expected loss is finite, the population criterion targets it even when the true scale varies. This equivalence does not extend to every Bayesian posterior summary.

[Yan, Zheng and Kottas](https://doi.org/10.1214/25-BA1507) give the density another degree of freedom. Their quantile-fixed generalized asymmetric Laplace family, which I call exAL, reduces to AL at shape $$\gamma=0$$. Every candidate density puts probability $$\tau$$ below its location. The *data* can put a different probability there when the density is misspecified.

For positive shape, the observed residual is the sum of an AL error and an independent positive shift. Even a positive residual can hide a negative AL error. The fit uses the probability of that hidden sign, so two observations on the same side of the line can exert different pulls.

When every conditional distribution is a translation of the same error law, each predictor value calls for the same best-fitting error location at fixed common scale and shape. A free intercept can absorb the discrepancy. With a unique optimum and full-rank design the population slope is preserved. If dispersion changes, the discrepancy can vary with the predictor. That's a possible explanation for these fits, not a claim that heteroskedasticity always displaces the slope.

<details id="latent-details" markdown="1">
<summary>How the extra shift changes the fitting equation</summary>

For admissible $$\gamma>0$$, write $$Y=\mu+U+DS$$, with $$U\sim\operatorname{AL}(0,\sigma,p)$$ independent of a standard half-normal $$S$$. With $$\Phi$$ the standard normal CDF,

$$
\begin{aligned}
g(\gamma)&=2e^{\gamma^2/2}\Phi(-\gamma),\\
p&=\tau/g(\gamma)<1,\\
D&=\sigma\gamma/(1-p).
\end{aligned}
$$

The positive displacement $$DS$$ is compensated by raising the internal AL index from $$\tau$$ to $$p$$: under the model, $$P(Y\leq\mu)=p\,g(\gamma)=\tau$$. The two opening designs had similar mean shapes (4.222 and 4.271) and mean internal AL indices (0.278 and 0.281). Those indices describe the latent error, not an observed 28th percentile. Both fitted densities put 5% of their own mass below their location; the actual data-generating distribution need not do so at the likelihood-selected location.

For residual $$r=y-\mu$$ the location score is

$$
T_\gamma(r)=P_\theta(U<0\mid U+DS=r),
$$

$$
\partial_\mu\log f_\theta(y)=\{p-T_\gamma(r)\}/\sigma.
$$

Differentiating the AL component's log density gives $$(p-\mathbf 1\{U<0\})/\sigma$$. Averaging this conditional on the observed residual gives the score above. For $$r\leq0$$ the latent error must be negative; for $$r>0$$ its sign remains uncertain. The figure plots that probability, not the location score.

{% include al_exal_figure.html name="latent-sign" width="900" height="450" mobile_height="530" alt="Ordinary AL assigns negative-sign probability one to negative observed residuals and zero to positive ones. At positive exAL shapes 0.5, 2, and 4.2, the probability remains one for nonpositive residuals and decreases continuously on the positive side, most slowly at shape 4.2." caption="The curves show the probability of a negative latent error given the observed residual in working-scale units. For AL the observed sign settles the question. At zero the AL convention is immaterial for continuous outcomes." %}

</details>

## Was the slope worth keeping?

I scored each fitted line on fresh data. Even the true fifth percentile incurs check loss, so I also calculated **excess loss**, the extra cost of using the fitted line in place of the truth.

<div class="al-exal-table" role="region" aria-labelledby="laplace-loss-caption" tabindex="0">
<table class="al-exal-loss-table">
  <caption id="laplace-loss-caption">Expected check loss in the Laplace experiment</caption>
  <colgroup><col class="method-column"><col><col></colgroup>
  <thead><tr><th scope="col">Fifth-percentile fit</th><th scope="col">Total loss</th><th scope="col">Excess loss</th></tr></thead>
  <tbody>
    <tr><th scope="row">True quantile</th><td>0.16513</td><td>0</td></tr>
    <tr><th scope="row">Direct QR / AL MLE</th><td>0.16689</td><td>0.001762</td></tr>
    <tr><th scope="row">Raw exAL</th><td>0.17118</td><td>0.006051</td></tr>
    <tr><th scope="row">Recentered exAL</th><td>0.16622</td><td>0.001095</td></tr>
  </tbody>
</table>
</div>

In the Laplace experiment, moving the exAL line removed 82% of its excess loss. Against direct QR, the saving was **38% of excess loss or 0.40% of total loss**. Same improvement, different denominators. The recentered line beat QR in 291 of 400 samples.

How much credit should exAL get? I tried estimating the slope by median regression and making the same intercept correction. That gave a slightly lower mean excess loss of 0.001024. With normal errors and constant scale, least squares followed by recentering edged out recentered exAL too. That made me suspect much of the gain came from recognizing the common slope.

{% include al_exal_figure.html name="check-loss" width="900" height="820" mobile_height="1180" alt="Mean excess check losses for three estimators in six designs. Recentered exAL has the lowest mean in the Laplace, normal, and Student designs; raw exAL has the lowest mean in the true and perturbed exAL designs; direct quantile regression is best in the varying-scale design." caption="Mean excess check loss × 1,000 across 400 samples of size 500 per design. Lower is better. The whiskers show ±2 Monte Carlo standard errors for each mean. Paired differences have their own uncertainty." %}

Among the three methods plotted, recentered exAL had the lowest mean loss for Laplace, normal and Student errors with common scale. Once the normal scale varied, the recentered line incurred **10.4 times the excess loss of direct QR** and lost all 400 paired comparisons.

I kept two checks on the cost of correcting a fit that was already close. With data drawn from exAL itself, replacing the intercept increased excess loss by 20%, about 0.08% of total loss. In one nearby, deliberately perturbed distribution the raw fit had a small, uncertain edge. These two rows tell me why I'd keep the uncorrected fit in the comparison. They say nothing about how common those distributions are in practice.

<details id="matched-details" markdown="1">
<summary>What if I use a Bayesian AL fit instead of maximum likelihood?</summary>

I added a follow-up comparison on the same 2,400 samples. For Bayesian AL I used the posterior mean of the fitted quantile line, with independent $$N(0,5^2)$$ priors on intercept and slope and $$\log\sigma\sim N(0,1.5^2)$$. The exAL estimator still uses a maximum-likelihood slope with a replacement intercept; its raw losses are in the figure above.

<div class="al-exal-table" role="region" aria-labelledby="matched-caption" tabindex="0">
<table class="al-exal-calibration-table">
  <caption id="matched-caption">Mean excess check loss × 1,000 at the fifth percentile</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Errors</th><th scope="col">Direct QR</th><th scope="col">Bayesian AL</th><th scope="col">exAL + shift</th></tr></thead>
  <tbody>
    <tr><th scope="row">Laplace</th><td>1.762</td><td>1.615</td><td>1.095</td></tr>
    <tr><th scope="row">Normal</th><td>0.890</td><td>0.838</td><td>0.581</td></tr>
    <tr><th scope="row">Student (5 df)</th><td>1.121</td><td>1.012</td><td>0.628</td></tr>
    <tr><th scope="row">True exAL</th><td>0.729</td><td>0.674</td><td>0.586</td></tr>
    <tr><th scope="row">Perturbed exAL</th><td>0.835</td><td>0.778</td><td>0.664</td></tr>
    <tr><th scope="row">Normal, varying scale</th><td>0.841</td><td>0.773</td><td>8.779</td></tr>
  </tbody>
</table>
</div>

With Laplace, normal and Student errors at constant scale, recentered exAL saved 0.25% to 0.34% of total loss relative to the AL posterior mean. It cost 7.71% more when normal scale varied. This comparison concerns one prior and one posterior summary. A posterior predictive fifth percentile would be a different forecast.

</details>

## How much calibration is too much?

If a fixed shift failed because the noise grew with $$x$$, why not let the shift grow too?

I gave the correction the true scale $$s(x)=1+0.4x$$. First I added $$cs(x)$$ to the raw line, taking $$c$$ to be the fifth percentile of the standardized residuals $$e_i/s(X_i)$$. That cut excess loss by 24.7% relative to the global shift. The hit curve still climbed.

So I tried a free intercept as well. I fitted the original residuals by ordinary fifth-percentile regression on a constant and $$s(X_i)$$, giving

$$
\widehat q^{C,2}(x)=\widehat q(x)+a+b\,s(x).
$$

The hit rates at $$x=-1$$ and $$x=1$$ came out at 5.07% and 5.32%. Excess loss fell by 90.4% relative to the global shift, a saving of 7.1% in total loss. Then I compared the fitted lines with direct QR. **All 400 matched to numerical precision.**

{% include al_exal_figure.html name="calibration-repair" width="900" height="580" mobile_height="960" alt="Two panels share a zero to 15 percent vertical scale. Raw exAL, global, proportional, and weighted proportional corrections retain rising conditional hit curves. The two-parameter correction coincides with direct quantile regression near 5 percent across the predictor range." caption="With the scale known, proportional adjustments leave a conditional trend. The second panel's two-parameter fit coincides with direct QR. Panels run left to right on desktop and top to bottom on phones. They average probabilities, not fitted coefficients; a flat average does not certify each fit." %}

Here's why. Write the original fit as $$\widehat\alpha+\widehat\beta x$$. The new one is

$$
(\widehat\alpha+a+b)+(\widehat\beta+0.4b)x.
$$

With unrestricted $$a,b$$ I can choose any intercept and slope. Using identical observations and the same unpenalized check-loss objective searches exactly the same set of lines as QR. With a unique solution, the starting fit has no influence on the answer. I'd replaced the entire line.

That happened because the scale was a nonconstant affine function of the only predictor. In a richer regression a correction using two coefficients may leave much of the original fit intact.

<details id="scale-details" markdown="1">
<summary>What the average curves hide, and why the weighted fit has fewer hits</summary>

For each fit I calculated the absolute gap between its conditional hit probability and 5%, then averaged over $$X$$ and finally over fits. Taking the absolute value first keeps errors of opposite signs from cancelling. Even the nearly flat QR curve corresponds to a mean absolute error of 1.07 percentage points.

<div class="al-exal-table" role="region" aria-labelledby="scale-calibration-caption" tabindex="0">
<table class="al-exal-calibration-table">
  <caption id="scale-calibration-caption">Varying-scale results over 400 samples with known scale</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Fit</th><th scope="col">Overall hit rate</th><th scope="col">Excess loss<br>&times; 1,000</th><th scope="col" aria-label="Mean absolute conditional calibration error, percentage points">Cond. error (pp)</th></tr></thead>
  <tbody>
    <tr><th scope="row">True quantile (oracle)</th><td>5.00%</td><td>0.000</td><td>0.00</td></tr>
    <tr><th scope="row">Raw exAL</th><td>6.84%</td><td>10.205</td><td>4.01</td></tr>
    <tr><th scope="row">Global correction</th><td>5.09%</td><td>8.779</td><td>3.27</td></tr>
    <tr><th scope="row">Proportional</th><td>5.10%</td><td>6.607</td><td>2.93</td></tr>
    <tr><th scope="row">Weighted proportional</th><td>4.13%</td><td>5.879</td><td>2.55</td></tr>
    <tr><th scope="row">Two-parameter / direct QR</th><td>5.22%</td><td>0.841</td><td>1.07</td></tr>
  </tbody>
</table>
</div>

The weighted version uses weights $$s(X_i)$$ when taking the quantile of $$e_i/s(X_i)$$. This minimizes check loss in the original units because $$\rho_\tau(e-cs)=s\rho_\tau(e/s-c)$$ for $$s>0$$. With only a proportional shift, the optimum balances weighted hits. Here it lowered loss but brought the ordinary hit rate down to 4.13%.

</details>

## How uncertain is the correction?

So far I've counted new observations below a line. Now I want a **95% interval for the true fifth percentile** at a particular $$x$$. That interval needs to reflect how the fitted line changes from sample to sample, including the adjustment I made to it.

At $$x=0$$ the entire answer is the new intercept. In the Laplace experiment, that's an estimate of $$-\log 10$$. I picked it from the lower tail of 500 residuals. How sure am I that I picked the right number?

I tried two ways of answering that question on the same 400 samples. In both I used a [Bayesian bootstrap](https://doi.org/10.1214/aos/1176345338) to give observations random weights and a **one-step approximation** to the corresponding fitted slope, not a full exAL refit. I kept the corrected point estimates and all 399 slope draws per sample identical across the two calculations.

First I varied the slope and recomputed the ordinary fifth percentile of the new residuals each time. Every residual still got equal weight. Then I used the same random observation weights for both the slope update and the residual percentile.

<div class="al-exal-table" role="region" aria-labelledby="propagation-caption" tabindex="0">
<table class="al-exal-loss-table">
  <caption id="propagation-caption">Nominal 95% intervals at x = 0: 400 Laplace samples</caption>
  <colgroup><col class="method-column"><col><col></colgroup>
  <thead><tr><th scope="col">Procedure</th><th scope="col">Coverage</th><th scope="col">Mean width</th></tr></thead>
  <tbody>
    <tr><th scope="row">Vary slope; equal residual weights</th><td>19.25%<br><small>77/400</small></td><td>0.112</td></tr>
    <tr><th scope="row">Fixed slope; bootstrap residual weights</th><td>93.50%<br><small>374/400</small></td><td>0.742</td></tr>
    <tr><th scope="row">Propagate both stages</th><td>94.25%<br><small>377/400</small></td><td>0.754</td></tr>
  </tbody>
</table>
</div>

Changing the slope moved the residuals, but the first calculation still chose the 25th smallest out of the same 500, each counting exactly once. It omitted variation in the tail weights and produced very narrow intervals. Letting those weights vary made a much larger difference at the origin than letting the slope vary: the fixed-slope control came close to the two-stage result. That is not a reason to freeze the slope at other predictor values.

These are uncertainty intervals for an unknown quantile, not prediction intervals for future responses. Neither bootstrap calculation is an ordinary exAL posterior, and propagating both stages offers no automatic coverage guarantee.

<details id="propagation-details" markdown="1">
<summary>How I would propagate uncertainty through a residual correction</summary>

For independent pairs used in both stages, here's a template based on Rubin's Bayesian bootstrap. [Lyddon, Holmes and Walker (2019)](https://doi.org/10.1093/biomet/asz006) describe bootstrap updating for loss minimizers. That background does not establish coverage for this two-stage approximation.

1. Draw observation weights $$W\sim\operatorname{Dirichlet}(1,\ldots,1)$$. Refit the working model using those weights, or use a justified approximation to that refit. Call the fitted quantile $$\widehat q^W$$.
2. Recompute residuals $$e_i^W=Y_i-\widehat q^W(X_i)$$. Use the same weights to re-estimate the correction. For a constant shift this gives the weighted residual quantile $$\widehat Q_{\tau,W}(e^W)$$.
3. Add that correction to the draw’s fitted quantile at the predictor of interest. Repeat and take the 2.5th and 97.5th percentiles of the resulting values for a pointwise interval.

Why might a more general adjustment help? Holding a fitted function $$q$$ fixed, its oracle correction at $$x$$ is $$Q_\tau(Y-q(X)\mid X=x)$$ by translation equivariance. A constant works everywhere only when that quantity is constant. For an adjustment using features $$Z(x)$$, write $$q_C(x)=q(x)+g(Z(x))$$. Its chosen class still has to capture the right pattern.

For a correction fitted by check loss in a prespecified class $$\mathcal G$$, the second and third steps become

$$
\begin{aligned}
&\widehat g^W\in\arg\min_{g\in\mathcal G}\\
&\qquad\sum_i W_i\,\rho_\tau\!\left(e_i^W-g(Z_i^W)\right),
\end{aligned}
$$

$$
\begin{aligned}
&\widehat q^{C,W}(x)\\
&\qquad=\widehat q^W(x)+\widehat g^W(Z^W(x)).
\end{aligned}
$$

Here $$Z^W$$ contains the predictors for the adjustment. Using the same weights in both stages preserves their dependence through the shared observations. If I estimate a scale from these data, I recompute it within each draw. The simple standardized-residual rule takes the quantile of $$e_i^W/s_i^W$$ with weights $$W_i$$; minimizing original-scale loss with a proportional correction instead uses weights proportional to $$W_i s_i^W$$.

In the affine-scale example, the two-parameter correction would recover weighted QR **draw by draw** when samples, weights and criterion match and the solution is unique. This follows algebraically; I did not run another simulation to establish it.

The reported recentered exAL intervals implement only the global correction with a one-step slope update. The direct QR comparator fully refits weighted QR using the same weights. I did not validate every correction class in this template or use a bias-corrected-and-accelerated (BCa) interval. Pointwise coverage requires appropriate regularity, stable fitting and a suitable sampling design.

With independent training and calibration samples I would reweight the two samples separately, predicting on the calibration data from each training refit. Dependent forecasts need a procedure that respects their time structure.

</details>

## Back to the two slopes

The recentered Laplace intervals covered the true fifth percentile about 94–95% of the time at $$x=-1,0,1$$. They were narrower on average than the direct QR bootstrap intervals at all three points.

When the normal scale varied, coverage at the origin was 96.25%. At $$x=-1$$ it was zero. At $$x=1$$ it was about 19%. Direct QR with the bootstrap gave about 95% at each point.

The wrong slope survived the intercept correction. The one-step approximation also relies on the common-shift structure, so this comparison tests the entire procedure, not the likelihood alone. Propagating uncertainty in a vertical shift cannot repair a wrong slope.

<details id="pointwise-details" markdown="1">
<summary>Pointwise coverage and interval widths</summary>

These are repeated-sample coverage rates for nominal 95% intervals at three fixed predictor values. They are not simultaneous bands or future-observation hit rates.

<div class="al-exal-table" role="region" aria-labelledby="laplace-pointwise-caption" tabindex="0">
<table class="al-exal-calibration-table">
  <caption id="laplace-pointwise-caption">Laplace errors: pointwise interval coverage</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Procedure</th><th scope="col">x = -1</th><th scope="col">x = 0</th><th scope="col">x = 1</th></tr></thead>
  <tbody>
    <tr><th scope="row">Bayesian AL posterior</th><td>60.00%</td><td>58.00%</td><td>59.75%</td></tr>
    <tr><th scope="row">Direct QR bootstrap</th><td>96.25%</td><td>96.50%</td><td>93.75%</td></tr>
    <tr><th scope="row">Recentered exAL bootstrap</th><td>95.00%</td><td>94.25%</td><td>94.75%</td></tr>
  </tbody>
</table>
</div>

Mean widths for recentered exAL were 0.811, 0.754 and 0.812, versus 1.074, 0.797 and 1.088 for direct QR. The Bayesian AL posterior widths were 0.427, 0.309 and 0.435. Narrower intervals are useful only alongside adequate coverage.

<div class="al-exal-table" role="region" aria-labelledby="scale-pointwise-caption" tabindex="0">
<table class="al-exal-calibration-table">
  <caption id="scale-pointwise-caption">Varying normal scale: pointwise interval coverage</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Procedure</th><th scope="col">x = -1</th><th scope="col">x = 0</th><th scope="col">x = 1</th></tr></thead>
  <tbody>
    <tr><th scope="row">Bayesian AL posterior</th><td>83.25%</td><td>63.00%</td><td>61.25%</td></tr>
    <tr><th scope="row">Direct QR bootstrap</th><td>95.25%</td><td>95.50%</td><td>94.50%</td></tr>
    <tr><th scope="row">Recentered exAL bootstrap</th><td>0.00%</td><td>96.25%</td><td>19.25%</td></tr>
  </tbody>
</table>
</div>

Here the corresponding recentered widths were 0.423, 0.437 and 0.532, versus 0.290, 0.410 and 0.703 for QR. Bayesian AL gave 0.180, 0.175 and 0.284. Its intervals are unadjusted posterior intervals, not bootstrap intervals. This does not compare against sandwich-adjusted Bayesian AL. With 400 samples, a coverage rate near 95% has Monte Carlo standard error about 1.1 percentage points; small differences should not be ranked.

</details>

<details id="intercept-details" markdown="1">
<summary>Why check the center and the width separately?</summary>

I removed the predictors and drew 100 samples of size 1,000 from a standard Laplace distribution. Here there's just one number to estimate, the fifth percentile $$-\log 10$$.

{% include al_exal_figure.html name="intervals" width="900" height="500" mobile_height="1100" alt="One hundred intervals for the true Laplace fifth percentile in each method. AL covers the true value in 56 samples, exAL covers it in none, and the Bayesian bootstrap covers it in 95. The exAL intervals all lie above the true value." caption="Each panel shows 100 central 95% intervals for the same unknown quantile, sorted separately by center. The reference is the true fifth percentile. Green intervals cover it; dashed gold intervals miss. AL and exAL use raw posteriors; the bootstrap panel estimates the sample quantile's uncertainty, not a corrected exAL posterior." %}

<div class="al-exal-table" role="region" aria-labelledby="posterior-interval-caption" tabindex="0">
<table class="al-exal-interval-table">
  <caption id="posterior-interval-caption">Laplace fifth-percentile intervals across 100 samples</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Method</th><th scope="col">Hit rate</th><th scope="col">Mean width</th><th scope="col">Coverage</th></tr></thead>
  <tbody>
    <tr><th scope="row">AL</th><td>5.11%</td><td>0.221</td><td>56/100</td></tr>
    <tr><th scope="row">exAL</th><td>7.67%</td><td>0.215</td><td>0/100</td></tr>
    <tr><th scope="row">Bayesian bootstrap</th><td>5.18%</td><td>0.547</td><td>95/100</td></tr>
  </tbody>
</table>
</div>

The hit rate averages the probability below each fitted quantile (posterior median for AL and exAL; bootstrap median in the third row). Coverage counts intervals containing the true quantile. AL came close on the first measure, but its intervals were too narrow. Every exAL interval missed on the high side. With data generated from exAL itself, its count was 91/100. These are small simulation studies, not coverage guarantees.

Without predictors, recentering removes the original location entirely. The sample quantile remains. The third panel uses the Bayesian bootstrap for that quantile. There's no exAL slope to credit here.

[Yang, Wang and He](https://doi.org/10.1111/insr.12114) discuss variance adjustment for Bayesian AL under misspecification. Adjusting the spread alone leaves a displaced center in place.

</details>

## What I'd fit next time

For a single percentile I'd start with direct QR. If the middle and tails seem to move together, I'd also try an exAL fit with a residual-intercept correction, alongside the same correction applied to median regression or least squares. I'd keep the raw fit in the comparison and look at both check loss and where the misses occur on fresh data.

If the misses still vary with the predictor, I'd revisit the slope. If I keep the correction, I'd repeat it inside the uncertainty calculation and check coverage away from the center of the predictor range.

For a forecast, I'd learn the correction from past forecasts whose outcomes had already arrived, then evaluate on a later period. My [note on checking quantile forecasts]({{ '/2025/12/04/checking-quantile-forecasts/' | relative_url }}) goes into the timing.

The next time I see 5.09%, I'll want to know where the flags were, what the line cost compared with QR, and whether I checked the intervals away from the origin.

## Experiment details

**Design.** Each of six designs used 400 independent samples of 500 training observations with $$X$$ uniform on $$[-\sqrt 3,\sqrt 3]$$. Five added independent errors to $$0.8X$$. I used standard Laplace, standard normal, $$\sqrt{3/5}\,t_5$$, exAL with $$(\tau,\mu,\sigma,\gamma)=(0.05,-1.9,0.3,4.2)$$ and a smooth perturbation of that density by a factor $$1+0.32h$$ with $$\lvert h\rvert\le1$$ and mean-zero $$h$$ under the reference law. The sixth used the varying normal scale above. Fits used multiple starting values for joint exAL maximum likelihood with common scale and shape. Numerical convergence cannot certify a global maximum.

**Scoring.** The residual fifth percentile was the 25th order statistic. I fitted corrections on the original training sample. The scale was known in the varying-scale comparison. I integrated hit probabilities and check loss over fresh observations under the known law before averaging across fits. With $$q_*$$ the true quantile, excess loss is

$$
\mathbb E_X\!\left[\int_{q_*(X)}^{\widehat q(X)}
\{F_{Y\mid X}(z)-\tau\}\,dz\right].
$$

The opening averages each have Monte Carlo standard error about 0.05 percentage points. In the Laplace example the paired recentered-minus-QR loss difference was −0.000667 (Monte Carlo standard error 0.000061). In the perturbed design the recentered-minus-raw gap was 0.000051 (0.000026).

**Follow-up comparisons.** I added the scale corrections and Bayesian AL comparison after examining the initial results. The Bayesian AL regression used independent normal priors with mean zero and standard deviation 5 for the intercept and slope, and $$\log\sigma\sim N(0,1.5^2)$$. I integrated numerically over the coefficients and log scale. The point estimator is the posterior mean line. The exAL regression point estimators use no prior.

**Interval calculations.** Both the QR and recentered exAL bootstrap procedures use the same 399 Dirichlet(1,…,1) draws per sample and central 95% pointwise intervals. The post hoc comparison at the origin changed only the residual weights in the second step. Its 77 and 377 are counts across samples, not counts of bootstrap draws. The recentered fit uses a linearized slope update under the centered, unit-variance common-shift design and a weighted residual quantile. These intervals differ from ordinary exAL posterior intervals. With 400 samples, the Monte Carlo standard error of a coverage estimate near 95% is about 1.1 percentage points. The separate intercept-only study used the same priors on intercept and log scale, with uniform admissible shape for exAL and zero shape for AL. I used importance sampling for exAL, quadrature for AL and the exact bootstrap rank distribution $$1+\operatorname{Binomial}(999,0.05)$$ for the sample quantile.

## References

- Jurečková, J., Picek, J., and Schindler, M. (2020). Empirical regression quantile processes. [Applications of Mathematics](https://doi.org/10.21136/AM.2020.0295-19).
- Lyddon, S. P., Holmes, C. C., and Walker, S. G. (2019). General Bayesian updating and the loss-likelihood bootstrap. [Biometrika](https://doi.org/10.1093/biomet/asz006).
- Koenker, R., and Bassett, G. (1978). Regression quantiles. [Econometrica](https://doi.org/10.2307/1913643).
- Yu, K., and Moyeed, R. A. (2001). Bayesian quantile regression. [Statistics & Probability Letters](https://doi.org/10.1016/S0167-7152(01)00124-9).
- Yan, Y., Zheng, X., and Kottas, A. (2026). A new family of error distributions for Bayesian quantile regression. [Bayesian Analysis](https://doi.org/10.1214/25-BA1507).
- Yang, Y., Wang, H. J., and He, X. (2016). Posterior inference in Bayesian quantile regression with asymmetric Laplace likelihood. [International Statistical Review](https://doi.org/10.1111/insr.12114).
- Rubin, D. B. (1981). The Bayesian bootstrap. [Annals of Statistics](https://doi.org/10.1214/aos/1176345338).

</div>

<script src="{{ '/public/js/al-exal-quantile-calibration.js' | relative_url }}" defer></script>
