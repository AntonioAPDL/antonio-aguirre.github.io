---
layout: post
published: true
title: "Quantile calibration in AL and exAL regression"
date: 2026-12-13
updated: 2026-12-15
last_modified_at: 2026-12-15
permalink: /2026/12/13/al-exal-quantile-calibration/
theme: Quantile calibration
compact_header: true
reading_time_main: 9
reading_time_methods: 7
tags: [quantile-regression, calibration, model-comparison]
description: "In the Gaussian simulation with changing spread, both models used maximum likelihood, estimated scale and the same residual correction. Total check loss was 0.128% lower for exAL."
excerpt: "In the maximum-likelihood comparison, corrected exAL closed 17.4% of the loss gap between corrected AL and the known fifth percentile."
image: /public/images/blog/al-exal-quantile-calibration/social.png
stylesheet: /public/css/al-exal-quantile-calibration.css
math: true
---

<div class="al-exal-note" markdown="1">

About 5% of the responses fell below the fitted exAL curve after a residual adjustment. In some parts of the predictor range the curve was too high, in others too low. The overall fraction concealed both errors.

AL denotes asymmetric Laplace regression and exAL its quantile-fixed extension. To isolate the contribution of the extra shape parameter, the comparison gives each family the same scale specification and the same choice between a constant shift and a shift proportional to the estimated scale.

<div id="where-the-warnings-occur"></div>

## The conditional fifth percentile
{: #setup-and-target}

The simulation generates independent pairs with $$X$$ uniform on $$[-\sqrt 3,\sqrt 3]$$ and

$$
\begin{aligned}
Y&=0.8X+(1+0.4X)Z,\\
Z&\sim N(0,1),\qquad Z\perp X.
\end{aligned}
$$

The response becomes more dispersed as $$x$$ increases. Its true fifth percentile is

$$
q_{.05}(x)=-1.64485+0.14206x.
$$

The median has slope 0.8, but the fifth percentile has a much smaller slope because the lower tail spreads downward. A constant shift cannot change a fitted line's slope.

Conditional on a fitted sample, the probability of interest is

$$
h(x)=P\{Y\leq\widehat q(x)\mid X=x\}.
$$

Conditional calibration means $$h(x)=0.05$$ throughout the predictor range. Agreement after averaging over $$x$$ is weaker: errors in opposite directions can cancel. Averaging over fitted samples can also conceal an unstable individual fit.

<div id="a-shift-can-also-change-the-slope"></div>
<div id="correct-the-residuals-not-just-the-average"></div>

## Two residual corrections

Let $$\widehat m(x)$$ be a fitted quantile signal, $$\widehat r(x)>0$$ its estimated relative scale, and $$e_i=Y_i-\widehat m(X_i)$$. The two adjustments are

$$
\begin{aligned}
\widehat q_G(x)&=\widehat m(x)+\widehat Q_{.05}(e),\\
\widehat b&=\widehat Q_{.05}(e/\widehat r),\\
\widehat q_S(x)&=\widehat m(x)+\widehat r(x)\widehat b.
\end{aligned}
$$

The **constant adjustment** adds the same number everywhere. The **standardized-residual correction** estimates a percentile after dividing by the fitted scale, then multiplies that percentile by the scale at the new predictor value.

With $$\widehat r(x)=1+\widehat kx$$, the second correction changes both intercept and slope:

$$
\begin{aligned}
&\widehat m(x)+b(1+\widehat kx)\\
&\qquad=(\widehat\beta_0+b)+(\widehat\beta_1+b\widehat k)x.
\end{aligned}
$$

For example, shifting the median line by $$-1.64485(1+0.4x)$$ gives the true fifth percentile in this simulation. This is algebra using the known scale, not an estimated exAL result.

{% include al_exal_figure.html name="quantile-corrections" width="900" height="630" mobile_height="790" alt="One preselected training sample. The upper panel compares the true fifth percentile with constant and standardized-residual corrections of the same exAL fit. The lower panel shows the corresponding probabilities of a response falling below each estimate." caption="Both corrections use the same fitted exAL model and estimated scale. The lower panel evaluates their conditional probabilities under the known generating distribution. This is one sample chosen before scoring, not the average of 400 fits; neither corrected curve is exact." %}

The correction has a specific assumption. If $$Y=\ell(x)+r(x)Z$$ with a common innovation law and $$m(x)=\ell(x)+r(x)a$$, then $$(Y-m)/r=Z-a$$. Its fifth percentile supplies the needed adjustment at every $$x$$. Knowing the scale alone is not sufficient: the quantile error must be proportional to it. Changing error shape, a missing nonlinear predictor, or a poor scale estimate can prevent this correction from working.

<details id="calibration-details" markdown="1">
<summary>Residual quantiles, weights, and assumptions</summary>

The lower weighted quantile is the first sorted value whose cumulative normalized weight reaches $$\tau$$. Equal weights are the default. Tied residuals can produce nonunique check-loss minimizers.

Standardizing residuals targets a pooled residual probability. It does not necessarily minimize check loss along the same correction direction. Positive homogeneity gives

$$
\begin{aligned}
&\rho_\tau(e_i-b\widehat r_i)\\
&\qquad=\widehat r_i\rho_\tau(e_i/\widehat r_i-b).
\end{aligned}
$$

The loss-minimizing multiplier uses weights $$w_i\widehat r_i$$ rather than $$w_i$$. The study included this risk-weighted correction as a secondary procedure before any scores were available. With constant scale the corrections coincide. Multiplying every relative scale by the same positive constant leaves corrected predictions unchanged.

For a same-sample, unpenalized affine-scale AL fit, zero minimizes the standardized correction objective because $$r(x)=1+kx$$ lies in the location-design span. The coefficient score conditions also admit a minimizing zero constant adjustment. Nonunique sample minimizers need not give identical coefficients. These identities do not generally hold for held-out corrections, Bayesian posterior means, or scale directions outside the location span.

A two-parameter adjustment $$m(x)+a+br(x)$$ with nonconstant affine $$r$$ spans every straight line. Minimizing unpenalized check loss on the calibration sample then recovers QR's minimizer set, not a new estimator. With constant scale the coefficients are unidentified; a log-scale direction instead expands the location class.

</details>

<div id="why-a-quantile-model-can-miss"></div>

## Fitting location, scale and shape
{: #al-and-exal-fitting}

Quantile regression (QR) minimizes check loss,

$$
\rho_\tau(u)=u\{\tau-\mathbf 1(u<0)\}.
$$

At $$\tau=0.05$$, an observation one unit below the estimate contributes 0.95 to the loss; one unit above contributes 0.05. For a continuous conditional law, the derivative of expected loss with respect to the proposed quantile $$a$$ is $$F(a\mid x)-\tau$$. The minimum is at the true conditional quantile. [Koenker and Bassett](https://doi.org/10.2307/1913643) develop the regression version of this criterion.

The asymmetric Laplace (AL) working density encodes check loss. With constant scale, unpenalized maximum likelihood (ML) has the same coefficient minimizers as QR. With varying scale, the location fit is weighted QR at fixed fitted scales; joint estimation also includes the log-scale term.

The [quantile-fixed extended AL family](https://doi.org/10.1214/25-BA1507), abbreviated exAL, adds a shape parameter and reduces to AL at zero shape. Each candidate density puts 5% of its own mass below its location. Under misspecification, however, maximizing likelihood can favor a location that is not the data's fifth percentile. Better in-sample likelihood does not imply lower future check loss. A nonzero fitted shape is not, by itself, a reason to apply a correction.

<details id="likelihood-details" markdown="1">
<summary>Working likelihoods and quantile targets</summary>

For $$e=y-m(x)$$ and $$s(x)=\sigma r(x)>0$$, the AL density is

$$
\begin{aligned}
f(y\mid x)&=\frac{\tau(1-\tau)}{\sigma r(x)}\\
&\quad\times\exp\!\left\{-\frac{\rho_\tau(e)}{\sigma r(x)}\right\}.
\end{aligned}
$$

At fixed positive relative scales, the coefficient fit uses weights $$1/r_i$$. Profiling the baseline scale gives

$$
\widehat\sigma=
\frac{\sum_i w_i\rho_\tau(e_i)/r_i}{\sum_i w_i}.
$$

Joint estimation retains $$\sum_i w_i\log r_i$$. Positive predictor-dependent weights preserve the unrestricted population quantile target, but can change its projection within a restricted, misspecified regression class. For distributions with atoms the target satisfies $$F(a-\mid x)\leq\tau\leq F(a\mid x)$$.

An exAL likelihood has a different location score when shape is nonzero. Sampling error, prior shrinkage, approximation error, and optimization failures are additional issues; they are not the same as a population displacement under misspecification. [Yu and Moyeed's Bayesian AL regression](https://doi.org/10.1016/S0167-7152(01)00124-9) does not identify a posterior mean with an unpenalized QR solution.

</details>

<div id="give-al-the-same-opportunity"></div>

## Check loss over 400 paired samples
{: #repeated-sample-comparison}

The simulation used 400 independent samples of 500 observations for each of two normal designs: the varying-scale example above and a constant-scale control. Predictor and normal draws were shared within each pair. Both AL and exAL fitted constant and estimated affine scales, with $$\lvert k\rvert\leq0.57$$ to keep scale positive across the full predictor support. Each estimated-scale model fitted its own scale.

Each procedure estimated its correction from the training observations. Integration over the known generating distribution then gave the expected loss on fresh data. AL received the same correction choices as exAL.

**Total loss** is expected check loss on a new observation. **Excess loss** subtracts the loss from using the true fifth percentile. **Calibration error** is the absolute difference between $$h(x)$$ and 5%, averaged over $$x$$ and then over fitted samples. Taking the absolute value first prevents errors from canceling. It is reported in percentage points (pp).

All exAL rows below use estimated affine scale; they differ only in the residual correction.

<div class="al-exal-table" role="region" aria-labelledby="primary-risk-caption" tabindex="0">
<table class="al-exal-risk-table">
  <caption id="primary-risk-caption">Check loss and calibration error under varying Gaussian spread, 400 samples fitted by maximum likelihood</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Procedure</th><th scope="col">Total loss</th><th scope="col">Excess<br>&times; 1,000</th><th scope="col">Cal. error<br>(pp)</th></tr></thead>
  <tbody>
    <tr data-procedure="QR"><th scope="row">QR / constant-scale AL</th><td>0.10397</td><td>0.830</td><td>1.09</td></tr>
    <tr data-procedure="AL"><th scope="row">AL, estimated scale</th><td>0.10390</td><td>0.762</td><td>1.04</td></tr>
    <tr data-procedure="exAL_raw"><th scope="row">exAL, unadjusted</th><td>0.10571</td><td>2.575</td><td>2.40</td></tr>
    <tr data-procedure="exAL_global"><th scope="row">exAL + constant adjustment</th><td>0.10406</td><td>0.920</td><td>1.15</td></tr>
    <tr data-procedure="exAL_standardized"><th scope="row">exAL + standardized correction</th><td>0.10377</td><td>0.629</td><td>0.94</td></tr>
    <tr data-procedure="Gaussian"><th scope="row">Gaussian location-scale</th><td>0.10354</td><td>0.406</td><td>0.76</td></tr>
  </tbody>
</table>
</div>

How much did the extra shape parameter buy once both models could adjust to the changing spread? Estimating scale improved AL modestly. Switching to unadjusted exAL increased loss, and the residual correction removed much of that increase.

Against **equally corrected estimated-scale AL**, corrected exAL reduced total loss by 0.000133. The reduction amounts to **0.128% of AL's total loss**, or **17.4% of its excess loss**. Both percentages use the same difference in loss. The second divides by the gap between AL and the known conditional quantile. It measures how much of that gap the change to exAL closed.

The primary paired 97.5% interval was 0.000085 to 0.000185. The two predeclared comparisons, one for ML and one for variational inference, used this level. The descriptive 95% interval was 0.000091 to 0.000177.

AL's standardized correction left its fit unchanged to numerical precision in this experiment, consistent with its sample objective. The fitted Gaussian location-scale model did better than either working family under normal truth. It is a fitted competitor, not the oracle. The exAL improvement over AL is small in total-loss terms and does not establish general superiority.

Across the 400 samples, common-scale exAL with a constant adjustment had mean conditional probabilities of 1.11% and 8.74% at $$x=-1$$ and $$x=1$$. Estimated scale and standardized-residual correction brought these to 5.07% and 5.05%. Those are averages over fits: the corrected procedure's mean absolute calibration error was still 0.94 percentage points.

The calibration samples here contain independent pairs. For a forecast, only residuals whose outcomes are already known can enter the correction. Evaluation then uses later outcomes at each horizon, as in the [note on checking quantile forecasts]({{ '/2025/12/04/checking-quantile-forecasts/' | relative_url }}).

<details id="comparison-details" markdown="1">
<summary>Matched controls and numerical checks</summary>

<div class="al-exal-table" role="region" aria-labelledby="ml-controls-caption" tabindex="0">
<table class="al-exal-controls-table">
  <caption id="ml-controls-caption">Matched maximum-likelihood comparisons under varying Gaussian spread, 400 samples</caption>
  <thead><tr><th scope="col">Working model</th><th scope="col">Correction</th><th scope="col">Total loss</th><th scope="col">Excess<br>&times; 1,000</th><th scope="col">Abs. error<br>(pp)</th></tr></thead>
  <tbody>
    <tr><th scope="row">AL, constant</th><td>None</td><td>0.10397</td><td>0.830</td><td>1.09</td></tr>
    <tr><th scope="row">AL, constant</th><td>Global</td><td>0.10397</td><td>0.830</td><td>1.09</td></tr>
    <tr><th scope="row">AL, affine</th><td>None</td><td>0.10390</td><td>0.762</td><td>1.04</td></tr>
    <tr><th scope="row">AL, affine</th><td>Global</td><td>0.10390</td><td>0.762</td><td>1.04</td></tr>
    <tr><th scope="row">AL, affine</th><td>Standardized</td><td>0.10390</td><td>0.762</td><td>1.04</td></tr>
    <tr><th scope="row">AL, affine</th><td>Risk-weighted</td><td>0.10390</td><td>0.769</td><td>1.05</td></tr>
    <tr><th scope="row">exAL, constant</th><td>None</td><td>0.11317</td><td>10.031</td><td>3.97</td></tr>
    <tr><th scope="row">exAL, constant</th><td>Global</td><td>0.11182</td><td>8.683</td><td>3.24</td></tr>
    <tr><th scope="row">exAL, affine</th><td>None</td><td>0.10571</td><td>2.575</td><td>2.40</td></tr>
    <tr><th scope="row">exAL, affine</th><td>Global</td><td>0.10406</td><td>0.920</td><td>1.15</td></tr>
    <tr><th scope="row">exAL, affine</th><td>Standardized</td><td>0.10377</td><td>0.629</td><td>0.94</td></tr>
    <tr><th scope="row">exAL, affine</th><td>Risk-weighted</td><td>0.10380</td><td>0.668</td><td>0.98</td></tr>
  </tbody>
</table>
</div>

The specified decomposition is constant-scale AL to estimated-scale AL, then unadjusted estimated-scale exAL, then corrected exAL. The three paired loss changes sum to the end-to-end change within each dataset. They do not provide a unique attribution to scale and likelihood. Separately estimated scales include scale re-estimation; frozen-scale controls answer a different question.

Three other calibration schemes used a fixed half-sample split, twofold out-of-fold corrections followed by a full refit, and an independent calibration sample of 500. All used the same 400 original datasets. Split and cross-fitted exAL improved more relative to their matched AL controls, but had higher absolute exAL loss than same-sample calibration. Independent calibration used 500 extra observations per dataset; its change in exAL loss was unresolved. These procedures do not supply a conformal guarantee. The policy comparison was not repeated for the variational estimates.

AL used profiled scale and weighted QR inside an affine-scale search. exAL used the normalized observed-data density, the nested AL candidate, and multiple starts on both sides of zero shape. A stopping criterion is not proof of a global maximum. All 400 primary ML pairs were retained. One Student-reference fit did not converge; it was excluded from that reference summary, not from the primary pair.

The numerical checks include integration at two resolutions, zero excess risk at the true quantile, total-risk identities, scale positivity, nested AL behavior, and correction objectives with ties. Loss intervals use 10,000 paired resamples of whole dataset IDs. They measure simulation uncertainty in mean loss differences, not confidence-interval coverage for the quantile.

</details>

**None of the exAL fits met all the MCMC diagnostic targets.** Across all 48 base fits, 22 passed every check in the four-chain comparison. The loss estimates below describe the performance of the computed variational predictions. The chains leave open how closely those fits approximate the exAL posterior.

<details id="inference-details" markdown="1">
<summary>Variational estimates and incomplete MCMC mixing</summary>

A second comparison used the same samples and variational Bayes (VB) posterior-mean signals followed by the same residual corrections. Corrected exAL reduced mean total loss by 0.000102 against corrected AL: **0.098% of total loss**, or **13.8% of excess loss**. The primary paired 97.5% interval was 0.000058 to 0.000148; the descriptive 95% interval was 0.000063 to 0.000142. These results evaluate the computed point procedure, not exact posterior inference or a posterior-predictive mixture quantile.

The common priors were independent $$N(0,10^2)$$ location coefficients, including the intercept, inverse-gamma(1, 1) baseline scale, and uniform $$k\in[-0.57,0.57]$$. exAL added a standard Cauchy shape prior truncated to its admissible domain. The fitted relative multiplier was averaged under the approximation, separately from baseline scale. Posterior means need not obey AL's unpenalized sample identities.

<div class="al-exal-table" role="region" aria-labelledby="vb-controls-caption" tabindex="0">
<table class="al-exal-controls-table">
  <caption id="vb-controls-caption">Matched variational comparisons under varying Gaussian spread, 400 samples</caption>
  <thead><tr><th scope="col">Working model</th><th scope="col">Correction</th><th scope="col">Total loss</th><th scope="col">Excess<br>&times; 1,000</th><th scope="col">Abs. error<br>(pp)</th></tr></thead>
  <tbody>
    <tr><th scope="row">AL, constant</th><td>None</td><td>0.10394</td><td>0.800</td><td>1.06</td></tr>
    <tr><th scope="row">AL, constant</th><td>Global</td><td>0.10394</td><td>0.809</td><td>1.06</td></tr>
    <tr><th scope="row">AL, affine</th><td>None</td><td>0.10386</td><td>0.726</td><td>1.01</td></tr>
    <tr><th scope="row">AL, affine</th><td>Global</td><td>0.10387</td><td>0.739</td><td>1.02</td></tr>
    <tr><th scope="row">AL, affine</th><td>Standardized</td><td>0.10388</td><td>0.740</td><td>1.02</td></tr>
    <tr><th scope="row">AL, affine</th><td>Risk-weighted</td><td>0.10389</td><td>0.752</td><td>1.04</td></tr>
    <tr><th scope="row">exAL, constant</th><td>None</td><td>0.10883</td><td>5.699</td><td>3.08</td></tr>
    <tr><th scope="row">exAL, constant</th><td>Global</td><td>0.10668</td><td>3.540</td><td>2.21</td></tr>
    <tr><th scope="row">exAL, affine</th><td>None</td><td>0.10737</td><td>4.237</td><td>3.23</td></tr>
    <tr><th scope="row">exAL, affine</th><td>Global</td><td>0.10431</td><td>1.178</td><td>1.30</td></tr>
    <tr><th scope="row">exAL, affine</th><td>Standardized</td><td>0.10377</td><td>0.638</td><td>0.95</td></tr>
    <tr><th scope="row">exAL, affine</th><td>Risk-weighted</td><td>0.10381</td><td>0.675</td><td>0.98</td></tr>
  </tbody>
</table>
</div>

All 3,200 primary variational fits passed their numerical/grid checks. Shape quadrature began at 48 nodes, with tolerance 0.001 and at most 1,536 nodes. Independent refinement passed on 48 preselected fits. A weaker-prior check was numerically valid on the 12-dataset subset, not a full prior-sensitivity study.

The four-chain MCMC cross-check did not establish adequate mixing for exAL. Only 22 of 48 base fits met all targets, and none of the exAL fits did. The targets were rank-normalized R-hat below 1.01 and bulk and tail ESS above 400; the largest R-hat was 1.13. Those chains therefore cannot validate the variational posterior approximation. The ML bootstrap study below is separate from this unresolved posterior calculation.

</details>

<div id="uncertainty-has-to-include-the-adjustment"></div>

## Pointwise bootstrap coverage
{: #confidence-interval-coverage}

There are two percentages to distinguish. A fifth-percentile estimate should have 5% of new responses below it. A nominal 95% confidence interval for that unknown percentile should contain the *true percentile* in 95% of repeated datasets. An interval for the next response is a third object.

The coverage study evaluated pointwise percentile-bootstrap intervals at $$x=-1,0,1$$ on 100 preselected varying-normal datasets. This comparison covers QR and estimated-scale AL/exAL, before and after standardized correction, not every procedure in the loss table. Every resample repeated coefficient, scale and shape fitting, optimizer-start selection, and residual correction. Resampling only the correction would omit uncertainty from the fitted model.

Each dataset supplied 1,999 full case resamples. All required refits completed. The table counts how often each nominal 95% interval contained the true fifth percentile, out of 100 independent training samples.

<div class="al-exal-table" role="region" aria-labelledby="pointwise-coverage-caption" tabindex="0">
<table class="al-exal-coverage-table">
  <caption id="pointwise-coverage-caption">Number of nominal 95% pointwise intervals containing the true fifth percentile in 100 samples</caption>
  <thead><tr><th scope="col">Procedure</th><th scope="col">x = -1</th><th scope="col">x = 0</th><th scope="col">x = 1</th></tr></thead>
  <tbody>
    <tr data-procedure="QR"><th scope="row">Quantile regression</th><td>98/100</td><td>95/100</td><td>94/100</td></tr>
    <tr data-procedure="AL"><th scope="row">AL, estimated scale</th><td>96/100</td><td>95/100</td><td>95/100</td></tr>
    <tr data-procedure="exAL_raw"><th scope="row">exAL, unadjusted</th><td>34/100</td><td>22/100</td><td>32/100</td></tr>
    <tr data-procedure="exAL_standardized"><th scope="row">exAL, standardized correction</th><td>97/100</td><td>96/100</td><td>96/100</td></tr>
  </tbody>
</table>
</div>

Unadjusted exAL's intervals often missed the true quantile in this example. The standardized correction changed that result substantially. AL's unadjusted and standardized procedures agree numerically here and share a row. **These coverage estimates remain exploratory.** One of 150 endpoint-stability checks exceeded the tolerance of 0.05 times the local response standard deviation. The counts provide too little evidence to rank the procedures by coverage.

With 100 datasets, estimated coverage near 95% has a Monte Carlo standard error of about **2.2 percentage points**. Differences of one or two counts do not establish superiority. The interval widths and uncertainty ranges for these coverage estimates are below. Narrow intervals around a biased estimate can miss the true quantile; width alone is not evidence of accuracy.

These results concern three fixed predictor values in one simulation. They do not validate simultaneous coverage, other distributions, or the variational posterior. [Morris, White and Crowther](https://doi.org/10.1002/sim.8086) discuss reporting coverage together with simulation uncertainty.

<details id="uncertainty-details" markdown="1">
<summary>Coverage calculation, widths, and stability checks</summary>

The intervals use the 2.5th and 97.5th percentiles of the full-refit predictions, with linear interpolation. The same resampled rows are used for fitting and correction. No failed draw is discarded or replaced by a favorable retry.

The original run used 399 resamples on 100 datasets and 999 on five fixed datasets. Two distinct AL endpoints moved beyond the 0.05-local-SD tolerance. Raw and standardized AL duplicated those checks. None of the 75 containment decisions changed. The original check therefore failed despite agreement on containment.

The earlier fits used older numerical-library versions. To keep the comparison on a common basis, the analysis replayed their resampling streams under the versions used in the point-risk study.

The separate extension increased all datasets to 1,999 draws, with ten datasets chosen in advance extended to 4,999. The largest endpoint change between 1,999 and 4,999 was 0.102 local response SD, at a QR lower endpoint for $$x=-1$$. One unadjusted exAL interval at $$x=0$$ changed whether it contained the true quantile, despite meeting the endpoint tolerance. Bootstrap draws are not additional independent datasets.

<div class="al-exal-table" role="region" aria-labelledby="pointwise-width-caption" tabindex="0">
<table class="al-exal-coverage-table">
  <caption id="pointwise-width-caption">Mean confidence-interval width, in response units</caption>
  <thead><tr><th scope="col">Procedure</th><th scope="col">x = -1</th><th scope="col">x = 0</th><th scope="col">x = 1</th></tr></thead>
  <tbody>
    <tr data-procedure="QR"><th scope="row">Quantile regression</th><td>0.304</td><td>0.415</td><td>0.715</td></tr>
    <tr data-procedure="AL"><th scope="row">AL, estimated scale</th><td>0.290</td><td>0.411</td><td>0.696</td></tr>
    <tr data-procedure="exAL_raw"><th scope="row">exAL, unadjusted</th><td>0.199</td><td>0.286</td><td>0.484</td></tr>
    <tr data-procedure="exAL_standardized"><th scope="row">exAL, standardized correction</th><td>0.266</td><td>0.405</td><td>0.640</td></tr>
  </tbody>
</table>
</div>

<div class="al-exal-table" role="region" aria-labelledby="coverage-precision-caption" tabindex="0">
<table class="al-exal-controls-table">
  <caption id="coverage-precision-caption">Pointwise 95% Wilson intervals for estimated coverage</caption>
  <thead><tr><th scope="col">Procedure</th><th scope="col">x = -1</th><th scope="col">x = 0</th><th scope="col">x = 1</th></tr></thead>
  <tbody>
    <tr data-procedure="QR"><th scope="row">Quantile regression</th><td>[93.0, 99.4]%</td><td>[88.8, 97.8]%</td><td>[87.5, 97.2]%</td></tr>
    <tr data-procedure="AL"><th scope="row">AL, estimated scale</th><td>[90.2, 98.4]%</td><td>[88.8, 97.8]%</td><td>[88.8, 97.8]%</td></tr>
    <tr data-procedure="exAL_raw"><th scope="row">exAL, unadjusted</th><td>[25.5, 43.7]%</td><td>[15.0, 31.1]%</td><td>[23.7, 41.7]%</td></tr>
    <tr data-procedure="exAL_standardized"><th scope="row">exAL, standardized correction</th><td>[91.5, 99.0]%</td><td>[90.2, 98.4]%</td><td>[90.2, 98.4]%</td></tr>
  </tbody>
</table>
</div>

These ranges describe the finite simulation's coverage uncertainty. They are not intervals for the response or for its fifth percentile. They do not include all uncertainty from the finite number of bootstrap draws.

The intervals concern an ML point procedure, not ordinary Bayesian posterior draws, posterior-predictive responses, or simultaneous bands. [Yang, Wang and He](https://doi.org/10.1111/insr.12114) discuss the separate issue of misspecified AL posterior uncertainty. A residual correction does not automatically fix that uncertainty.

</details>

<div id="when-the-correction-is-the-wrong-move"></div>

The two percentages refer to different repetitions. For a fifth percentile, the question is how often a new response falls below the curve. For interval coverage, each new training sample produces another interval. How often does that interval contain the true fifth percentile at a fixed predictor value?

## When a common standardized shift fails
{: #when-correction-does-not-help}

A correction estimates another quantity from a finite sample. If the original target is already right, that extra estimate can add variability. In 200 samples generated from varying-scale exAL itself, standardized-residual correction increased mean check loss by 0.000087, with a paired 95% interval of 0.000034 to 0.000140.

{% include al_exal_figure.html name="correction-limits" width="900" height="400" mobile_height="450" alt="Average conditional probabilities over 200 fits with error shape changing at zero. The unadjusted and standardized curves both miss the 5% target across most predictor values." caption="Reversing a skewed error at zero changes the true fifth percentile discontinuously. A straight line plus an affine-scale correction cannot represent that target. The curves average 200 fitted samples; the break is intentional, not missing data." %}

In the changing-shape example, the variance stayed the same but the error was reflected at $$x=0$$. The corrected fit's average absolute calibration error remained 4.51 percentage points. A scale correction cannot reproduce a quantile jump with a straight line.

Two further controls used additive Laplace errors and quadratic spread fitted with an affine scale. With Laplace errors, mean excess loss increased from 1.377 to 1.536 (&times; 1,000) when replacing the constant adjustment with the standardized correction. Under quadratic spread, correcting improved loss relative to the unadjusted fit but did not remove the conditional calibration error. Positive fitted scale is not sufficient evidence that the proportional-gap assumption holds.

<div id="what-i-would-keep"></div>

## What the Gaussian comparison establishes
{: #results-and-limitations}

In this Gaussian example, estimating scale helped AL, and a standardized-residual correction gave exAL a further small reduction in total check loss. Gaussian location-scale fitting was stronger under its correctly specified distribution. With Laplace errors, estimating the standardized adjustment increased excess loss relative to a constant adjustment.

The changing-shape example gives a reason to inspect the standardized residuals on either side of a suspected change before pooling them. Reflecting the errors at zero left their variance unchanged. The corrected line still missed the jump in the fifth percentile.

## References

- Koenker, R., and Bassett, G. (1978). Regression quantiles. [Econometrica](https://doi.org/10.2307/1913643).
- Yu, K., and Moyeed, R. A. (2001). Bayesian quantile regression. [Statistics & Probability Letters](https://doi.org/10.1016/S0167-7152(01)00124-9).
- Yan, Y., Zheng, X., and Kottas, A. (2026). A new family of error distributions for Bayesian quantile regression. [Bayesian Analysis](https://doi.org/10.1214/25-BA1507).
- Yang, Y., Wang, H. J., and He, X. (2016). Posterior inference in Bayesian quantile regression with asymmetric Laplace likelihood. [International Statistical Review](https://doi.org/10.1111/insr.12114).
- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods. [Statistics in Medicine](https://doi.org/10.1002/sim.8086).

</div>

<script src="{{ '/public/js/al-exal-quantile-calibration.js' | relative_url }}" defer></script>
