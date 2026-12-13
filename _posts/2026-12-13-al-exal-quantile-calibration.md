---
layout: post
published: true
title: "Right on average, wrong conditionally"
date: 2026-12-13
updated: 2026-12-13
last_modified_at: 2026-12-13
permalink: /2026/12/13/al-exal-quantile-calibration/
theme: Quantile calibration
tags: [quantile-regression, bayesian-inference, calibration, scoring-rules]
description: "Two fifth-percentile fits have the same average hit rate. Residual correction improves one, but leaves the other wrong across the predictor."
excerpt: "When can a residual quantile repair an extended asymmetric Laplace fit? A comparison of intercept bias, conditional calibration, and fresh-data check loss."
image: /public/images/blog/al-exal-quantile-calibration/social.png
stylesheet: /public/css/al-exal-quantile-calibration.css
math: true
---

<div class="al-exal-note" markdown="1">

I would have been quite happy with 5.09%.

I was playing with fifth-percentile regression in a few simulations. I fitted an extended asymmetric Laplace (exAL) line, shifted its intercept using a quantile of its training residuals, and calculated how often a fresh observation would fall below it. The target was 5%. In two designs, I got an average of 5.09%.

That pooled average is a **marginal hit rate**. **Conditional calibration** asks whether the rate is 5% at each predictor value. I checked those probabilities next.

{% include al_exal_figure.html name="same-average" width="900" height="500" mobile_height="500" alt="Recentered exAL fits have nearly identical average hit rates. The conditional hit curve is close to 5 percent for Laplace errors with common scale, but rises sharply with the predictor for normal errors with varying scale." caption="Probability that a fresh observation falls below the recentered fifth-percentile line, averaged over 400 training samples at each predictor value. The dashed line is the 5% target. Averaging over the predictor gives 5.09% in both designs after rounding; this agreement is a coincidence, not a property of the correction." %}

In the varying-scale design, the probability is 1.13% at $$x=-1$$ and 8.83% at $$x=1$$. For a lower-tail monitoring rule, those rates mean roughly one crossing in 89 observations at one predictor value and one in 11 at the other. The intended rate was one in 20 at either value.

The Laplace example is encouraging: an intercept shift nearly repairs its conditional hit curve. The varying-scale example shows why the same correction cannot be a general solution.

## Why AL targets a quantile

Suppose I propose a fifth percentile, $$q$$. For every observation below it, charge 95 cents per unit of distance. For every observation above it, charge five cents per unit. For the residual $$u=y-q$$, this is **check loss**, also called pinball loss:

$$
\rho_\tau(u)=u\{\tau-\mathbf{1}(u<0)\}.
$$

For a continuous conditional distribution, differentiating expected loss with respect to the proposed threshold gives

$$
\begin{aligned}
&\frac{d}{dq}\,\mathbb E[\rho_\tau(Y-q)\mid X=x]\\
&\qquad=F_{Y\mid X=x}(q)-\tau.
\end{aligned}
$$

The derivative is zero at the conditional quantile. This is the criterion behind [Koenker and Bassett's (1978) quantile regression](https://doi.org/10.2307/1913643): estimate the quantile without specifying the rest of the response distribution.

The **asymmetric Laplace** likelihood, or AL, uses exactly this criterion; [Yu and Moyeed (2001)](https://doi.org/10.1016/S0167-7152(01)00124-9) use it for Bayesian quantile regression. Apart from a term constant in location and scale, its negative log density is

$$
\log\sigma+\frac{\rho_\tau(y-q)}{\sigma}.
$$

With a common positive scale, unpenalized AL maximum likelihood and direct quantile regression have the same coefficient minimizers, even when scale is estimated. If the true conditional quantile is unique and belongs to the regression class, the population criterion targets it. The errors need not be AL: skewness, heavy tails, or heteroskedasticity are allowed, provided expected check loss is finite.

A weaker property survives a wrong regression shape. Under these differentiability conditions, a free intercept makes the *population-average* hit rate equal $$\tau$$ at an interior optimum. The intercept derivative averages $$F_{Y\mid X}(q(X))-\tau$$ over $$X$$: large conditional errors can cancel out. An in-sample hit rate is weaker evidence still.

This equivalence concerns unpenalized maximum likelihood, not every Bayesian AL estimate. Shrinkage or a posterior mean can change the point estimate; interval calibration is another question.

## What changes with exAL

[Yan, Zheng, and Kottas (2026)](https://doi.org/10.1214/25-BA1507) introduced a quantile-fixed generalized asymmetric Laplace family, called exAL here. A shape parameter $$\gamma$$ changes the density while its designated quantile remains at its location $$\mu$$. Setting $$\gamma=0$$ recovers AL.

That is a property of each candidate density: $$F_\theta(\mu)=\tau$$. If the data instead come from $$F_0$$, selecting the candidate with the highest expected log likelihood does not, by itself, imply $$F_0(\mu)=\tau$$.

### A latent AL error and a positive shift

The stochastic representation in Yan, Zheng, and Kottas helps explain the difference. For admissible positive shape, $$\gamma>0$$,

$$
\begin{aligned}
Y&=\mu+U+DS,\\
U&\sim\operatorname{AL}(0,\sigma,p),\\
S&\sim\operatorname{HalfNormal}(0,1),\quad U\perp S,
\end{aligned}
$$

with

$$
D=\frac{\sigma\gamma}{1-p},\qquad p=\frac{\tau}{g(\gamma)},
$$

$$
g(\gamma)=2e^{\gamma^2/2}\Phi(-\gamma).
$$

Here $$\Phi$$ is the standard normal CDF, and admissibility requires $$p<1$$. The positive displacement $$DS$$ is offset by increasing the internal AL index from $$\tau$$ to $$p$$. In fact, $$\Pr(Y\leq\mu)=p\,g(\gamma)=\tau$$ under the model. The location remains its designated quantile, not its mean.

For AL, an observed residual is also the AL error. With the extra displacement, even a positive observed residual can conceal a negative $$U$$. Define

$$
T_\gamma(r)=\Pr_\theta(U<0\mid U+DS=r).
$$

The location score becomes

$$
\frac{\partial}{\partial\mu}\log f_\theta(y)
=\frac{p-T_\gamma(y-\mu)}{\sigma}.
$$

Ordinary AL uses the observed negative-residual indicator; exAL uses a model-dependent probability of a negative *latent* residual. Observations on the same side of the fitted quantile can therefore exert different pulls.

{% include al_exal_figure.html name="latent-sign" width="900" height="450" mobile_height="530" alt="Ordinary AL assigns negative-sign probability one to negative observed residuals and zero to positive ones. At positive exAL shapes 0.5, 2, and 4.2, the probability remains one for nonpositive residuals and decreases continuously on the positive side, most slowly at shape 4.2." caption="Latent negative-sign probabilities at target level 0.05, computed from the stochastic representation. Residuals are divided by the working scale. AL jumps at zero; its value at that point is immaterial for continuous data. Positive-shape curves are continuous and equal one for nonpositive residuals. These are latent probabilities, not location scores." %}

## When a shift is enough

Suppose the true regression is a location shift:

$$
Y=X^\top\beta+\varepsilon,\qquad \varepsilon\perp X.
$$

The conditional error law is common across predictors; only location changes. Here $$X$$ excludes the freely estimated intercept.

For fixed common scale and shape, let $$a$$ be the best-fitting location for $$\varepsilon$$. At predictor value $$x$$, that location is simply $$a+x^\top\beta$$. With a unique location optimum and a full-rank design, a free intercept can absorb the displacement while retaining the population slope. The best-fitting $$a$$ need not equal $$Q_\tau(\varepsilon)$$, and this argument does not guarantee good estimates in a small sample.

That suggested a simple adjustment to try: keep the estimated slope and replace the intercept with a quantile of the slope residuals,

$$
\widehat a_\tau^C
=\widehat Q_\tau\{Y_i-X_i^\top\widehat\beta\}_{i=1}^n,
$$

$$
\widehat q_\tau^C(x)=\widehat a_\tau^C+x^\top\widehat\beta.
$$

Equivalently, add a quantile of the ordinary residuals to the fitted line. For a fixed slope, this minimizes training-sample check loss over vertical shifts. Fresh-data loss can still worsen, and a shift cannot repair a wrong slope.

In the Laplace experiment, the true slope was 0.8. The exAL slope had root mean squared error **0.076**, compared with **0.181** for direct fifth-percentile regression. Yet its intercept was too high by 0.427 on average. Replacing the intercept reduced the mean error to -0.004, and the average fresh-data hit rate fell from 7.74% to 5.09%.

There were 500 training observations, so only about 25 were expected below the true fifth percentile. Direct quantile regression uses all 500, but observations near the tail threshold are sparse. When the distribution moves by a common shift, its more densely observed middle can help estimate the tail's slope. The varying-scale example below breaks that common-shift assumption.

## Did recentering reduce fresh-data loss?

I compared three point estimators on the same samples:

- **Direct QR / AL MLE:** unpenalized fifth-percentile regression, also the common-scale AL likelihood maximizer.
- **Raw exAL:** joint numerical maximum likelihood over intercept, slope, common scale, and shape.
- **Recentered exAL:** the same exAL slope with its intercept replaced by the residual fifth percentile.

These are not posterior means or posterior predictive quantiles. For each fitted line, I calculated fresh-data risk $$R(q)=\mathbb E[\rho_\tau(Y-q(X))]$$ by integrating over the known generating distribution.

Even the true conditional quantile $$q_*$$ incurs loss because outcomes vary. **Excess loss** subtracts that unavoidable baseline:

$$
\begin{aligned}
&R(\widehat q)-R(q_*)\\
&\quad=\mathbb E_X\!\left[
\int_{q_*(X)}^{\widehat q(X)}
\{F_{Y\mid X}(z)-\tau\}\,dz
\right].
\end{aligned}
$$

{% include al_exal_figure.html name="check-loss" width="900" height="820" mobile_height="1180" alt="Mean excess check losses for three estimators in six designs. Recentered exAL has the lowest mean in the Laplace, normal, and Student designs; raw exAL has the lowest mean in the true and perturbed exAL designs; direct quantile regression is best in the varying-scale design." caption="Mean excess check loss multiplied by 1,000, from 400 samples of size 500 per design. Smaller values are better. All six designs use the same plotted scale; compare methods within a design. Whiskers extend two Monte Carlo standard errors on either side of each mean; they are not intervals for paired method differences. Symbols distinguish methods independently of color. These are simulation averages, not claims of dominance in other settings." %}

The Laplace results illustrate why total and excess loss should be reported together.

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

Recentering removed 82% of raw exAL's excess loss. Compared with direct regression, it saved 38% of excess loss, or **0.40% of total loss**: the same difference against different denominators. It beat direct regression in 291 of 400 paired samples. The mean loss difference was -0.000667, with Monte Carlo standard error 0.000061 across training samples.

The gain was not specific to exAL. Median regression followed by the same residual correction gave slightly lower Laplace excess loss, 0.001024. With normal errors, least squares followed by recentering also edged it out. Much of the improvement comes from using the common-slope structure.

When I generated from exAL itself, **raw exAL had the lowest mean loss**. Replacing its intercept increased excess loss by 20%, about 0.08% of total loss. Raw exAL also had the lowest mean among the three in the perturbed exAL design. Its small advantage over recentering in that design should not be read as decisive: the recentered-minus-raw difference was 0.000051, with Monte Carlo standard error 0.000026. I would retain the raw fit in a comparison rather than assume correction must improve it.

## A constant shift cannot repair a changing scale

For the second opening curve, I changed the normal design so that noise increases with the predictor:

$$
\begin{aligned}
Y&=0.8X+(1+0.4X)Z,\\
Z&\sim N(0,1),\quad Z\perp X.
\end{aligned}
$$

The predictor is uniform on $$[-\sqrt{3},\sqrt{3}]$$, so the scale remains positive. The median slope is still 0.8, but the fifth-percentile slope is

$$
0.8+0.4\,\Phi^{-1}(0.05)\approx0.142.
$$

The two opening designs estimated nearly the same shape and internal AL index:

<div class="al-exal-table" role="region" aria-labelledby="shape-comparison-caption" tabindex="0">
<table class="al-exal-loss-table">
  <caption id="shape-comparison-caption">Both target the fifth percentile; means over 400 fits</caption>
  <colgroup><col class="method-column"><col><col></colgroup>
  <thead><tr><th scope="col">Quantity</th><th scope="col">Laplace</th><th scope="col">Normal, varying scale</th></tr></thead>
  <tbody>
    <tr><th scope="row">Mean shape</th><td>4.222</td><td>4.271</td></tr>
    <tr><th scope="row">Mean internal AL index</th><td>0.278</td><td>0.281</td></tr>
    <tr><th scope="row">True slope</th><td>0.800</td><td>0.142</td></tr>
    <tr><th scope="row">Mean exAL slope</th><td>0.800</td><td>0.543</td></tr>
    <tr><th scope="row">Corrected marginal hit rate</th><td>5.09%</td><td>5.09%</td></tr>
  </tbody>
</table>
</div>

The index $$p$$ belongs to the latent AL component: values near 0.28 do **not** mean exAL estimates the observed 28th percentile. Nor does a similar fitted shape imply similar conditional calibration, as the opening figure shows. After global recentering, the varying-scale line's mean intercept error was less than 0.001, but its slope remained much too steep.

That produced the second average of 5.09%. The corrected fit incurred **10.4 times** direct regression's excess loss and lost all 400 paired comparisons.

With changing conditional dispersion, a common working scale can make the latent-sign discrepancy depend on the predictor. A location adjustment need no longer be constant, and the fitted slope can change. This explains the contrast in these experiments; it is not a claim that heteroskedasticity always makes exAL inconsistent.

### Letting the correction follow scale

I also tried scaling the residual correction. For a positive scale function $$s(x)$$ and training residuals $$e_i=Y_i-\widehat q(X_i)$$, use

$$
c=\widehat Q_\tau\{e_i/s(X_i)\}_{i=1}^n,
$$

$$
\widehat q^{C,s}(x)=\widehat q(x)+s(x)c.
$$

Unlike a global shift, this can change slopes. I reconstructed the same 400 varying-scale samples and supplied the **true** $$s(x)=1+0.4x$$, rather than estimating it.

This **proportional correction** reduced mean excess loss by 24.7% relative to global correction. It did not remove the conditional trend. I also tried a **weighted proportional correction**, taking the residual quantile with weights proportional to $$s(X_i)$$. That minimizes empirical check loss in the original response units within this one-coefficient class. It lowered loss again, but its overall hit rate fell to 4.13%: a constrained loss optimum need not have the desired marginal hit rate.

### When calibration replaces the fit

I tried one more correction. Writing the raw line as $$\widehat q(x)=\widehat\alpha+\widehat\beta x$$, I allowed both a constant and a multiple of scale:

$$
\widehat q^{C,2}(x)=\widehat q(x)+a+b\,s(x).
$$

I estimated $$a$$ and $$b$$ by unpenalized quantile regression of the original residuals on an intercept and $$s(X_i)$$. All corrections used the same 500 observations as the original fit; evaluation integrated the known distribution of fresh observations.

{% include al_exal_figure.html name="calibration-repair" width="900" height="580" mobile_height="960" alt="Two panels share a zero to 15 percent vertical scale. Raw exAL, global, proportional, and weighted proportional corrections retain rising conditional hit curves. The two-parameter correction coincides with direct quantile regression near 5 percent across the predictor range." caption="Conditional hit probabilities averaged over 400 training fits. Left: raw exAL and constrained corrections. Right: global correction and the two-parameter fit, which coincides with direct QR. Both panels use the same scales and 5% reference. Each curve averages probabilities, not coefficients; individual fits need not be calibrated even when their mean curve is almost flat." %}

The two-coefficient correction looked much better: hit rates at $$x=-1$$ and $$x=1$$ were 5.07% and 5.32%. Compared with the global correction, excess loss fell by 90.4% and total loss by 7.1%. Then I compared it with direct QR. Every fitted line agreed to numerical precision across all 400 samples.

The explanation is in the scale function. Since $$s(x)=1+0.4x$$, the corrected line has intercept and slope

$$
\begin{aligned}
\alpha'&=\widehat\alpha+a+b,\\
\beta'&=\widehat\beta+0.4b.
\end{aligned}
$$

Unrestricted $$a$$ and $$b$$ can produce any intercept and slope. Minimizing check loss over these corrections is just linear quantile regression in different coordinates. The minimizer sets coincide; with a unique solution, the exAL starting fit cannot affect the final point estimate. This depends on the affine scale and unrestricted corrections, not scale-dependent calibration in general.

I also measured each fit's absolute conditional calibration error,

$$
\mathbb E_X\!\left[
\left\lvert F_{Y\mid X}\{\widehat q(X)\}-\tau\right\rvert
\right],
$$

and only then averaged over replications. The final column below reports this error in percentage points; it does not take the absolute error of the average curve.

<div class="al-exal-table" role="region" aria-labelledby="scale-calibration-caption" tabindex="0">
<table class="al-exal-calibration-table">
  <caption id="scale-calibration-caption">Mean fresh-data results: 400 samples, known scale</caption>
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

The two-parameter correction reduced that conditional error by 67.2% relative to the global shift, but the remaining 1.07 percentage points show why the mean curve is not enough. Nor is this an efficiency gain over direct QR: it is the same estimator.

The scale was known in this experiment. Estimating it would add uncertainty, as can giving the correction more coefficients. Here, the extra flexibility did not improve exAL; it replaced it with QR.

## Uncertainty about a quantile is a separate experiment

An estimated fifth percentile also needs an uncertainty assessment. I drew 100 independent samples of size 1,000 from standard Laplace data, omitted predictors, and calculated central 95% intervals for the one unknown quantile. This is separate from the regression point-estimator comparison.

{% include al_exal_figure.html name="intervals" width="900" height="500" mobile_height="1100" alt="One hundred intervals for the true Laplace fifth percentile in each method. AL covers the true value in 56 samples, exAL covers it in none, and the Bayesian bootstrap covers it in 95. The exAL intervals all lie above the true value." caption="Each segment is a central 95% interval for the same unknown fifth percentile, using one independent sample of size 1,000. Intervals are sorted separately by their centers within each method. Solid green segments contain the true value; dashed gold segments miss it. The horizontal reference is the true value, -2.303. These are parameter-uncertainty intervals, not ranges intended to contain 95% of future responses." %}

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

The hit-rate column averages the true probability below each posterior-median estimate. The last column instead counts intervals containing the fixed true quantile. AL estimated the quantile level reasonably well but its intervals were too narrow in this experiment. Every exAL interval missed on the high side. With exAL-generated data, the corresponding exAL count was 91/100.

These counts have Monte Carlo uncertainty. Zero successes in 100 trials still permits a success probability up to about 3.6% in a two-sided exact 95% binomial interval. None of these counts is a universal coverage guarantee.

With only an intercept, recentering cancels the fitted location, leaving the sample quantile. [Rubin's (1981) Bayesian bootstrap](https://doi.org/10.1214/aos/1176345338) randomizes observation weights; in this intercept-only case, I can calculate its quantile distribution exactly from order statistics. There is no exAL slope left to contribute.

Getting the point estimate closer to the target does not settle interval calibration. [Yang, Wang, and He (2016)](https://doi.org/10.1111/insr.12114) discuss why ordinary AL posterior uncertainty can need adjustment under misspecification. Simply widening an interval would not fix a displaced center, either.

## Back to the first plot

I would keep the raw fit, global correction, and direct QR in the same comparison. Average hit rates, conditional curves, and check loss answer different questions. The two averages of 5.09% were a good reason to look further, not a reason to stop.

These are independent-regression simulations, with calibration fitted on the training observations. For actual forecasts, I would use a separate chronological calibration period and a later test period, respecting when outcomes become available. My [note on checking quantile forecasts]({{ '/2025/12/04/checking-quantile-forecasts/' | relative_url }}) covers that setup. An interval for an unknown quantile also remains distinct from a prediction interval intended to contain future observations.

## Experiment details

**Regression designs.** The six designs use 400 independent training samples each, for 2,400 samples of size 500. In every design, $$X$$ is uniform on $$[-\sqrt{3},\sqrt{3}]$$. Five have slope 0.8 and independent additive errors: standard Laplace, standard normal, $$\sqrt{3/5}\,t_5$$, exAL with $$(\tau,\mu,\sigma,\gamma)=(0.05,-1.9,0.3,4.2)$$, or a perturbed version of that exAL density. The perturbation multiplies the density by $$1+0.32h$$, where $$h$$ is a fixed smooth function bounded by one in absolute value, with mean zero under the reference density. These constraints keep the perturbed density positive and normalized. The sixth design uses the varying normal scale defined above. The residual intercept is the 25th ordered slope residual. ExAL fits use multiple initializations and estimate a common scale and shape; numerical convergence does not certify a global likelihood maximum.

**Evaluation.** Risks and hit rates integrate the known conditional distributions before averaging over fits. The opening average hit rates have Monte Carlo standard errors of about 0.05 percentage points each. Losses use $$\rho_\tau$$, not doubled quantile score; multiplication by 1,000 is labeled explicitly. Auxiliary median-regression and least-squares fits use the same residual-intercept correction. The shape table averages each fit's internal index, not the index at the mean shape.

**Calibration comparison.** The corrections reuse the original samples, seeds, and exAL coefficients. The proportional correction takes the 25th ordered standardized residual. Its weighted version uses weights $$s(X_i)$$ because, for positive scale, $$\rho_\tau(e_i-cs_i)=s_i\rho_\tau(e_i/s_i-c)$$. I checked both QR fits against a linear-programming solver on all 400 samples; the largest coefficient discrepancy between them was below $$2\times10^{-13}$$. Absolute conditional error is integrated separately for each fitted line, splitting where it crosses the true quantile. I added these corrections while exploring the initial results, rather than fixing the whole comparison in advance.

**Posterior calculations.** The separate interval illustration uses independent priors $$\mu\sim N(0,5^2)$$ and $$\log\sigma\sim N(0,1.5^2)$$. Shape is uniform over its admissible range for exAL and fixed at zero for AL. ExAL calculations use importance sampling, AL uses quadrature, and the intercept-only Bayesian bootstrap uses the exact order-statistic rank distribution $$1+\operatorname{Binomial}(999,0.05)$$. Its intervals therefore require no simulation of bootstrap weights. These numerical posterior calculations are not MCMC output.

## References

- Koenker, R., and Bassett, G. (1978). Regression quantiles. [Econometrica](https://doi.org/10.2307/1913643).
- Yu, K., and Moyeed, R. A. (2001). Bayesian quantile regression. [Statistics & Probability Letters](https://doi.org/10.1016/S0167-7152(01)00124-9).
- Yan, Y., Zheng, X., and Kottas, A. (2026). A new family of error distributions for Bayesian quantile regression. [Bayesian Analysis](https://doi.org/10.1214/25-BA1507).
- Yang, Y., Wang, H. J., and He, X. (2016). Posterior inference in Bayesian quantile regression with asymmetric Laplace likelihood. [International Statistical Review](https://doi.org/10.1111/insr.12114).
- Rubin, D. B. (1981). The Bayesian bootstrap. [Annals of Statistics](https://doi.org/10.1214/aos/1176345338).

</div>
