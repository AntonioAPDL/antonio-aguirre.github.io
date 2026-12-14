---
layout: post
published: true
title: "When a fifth percentile needs a different slope"
date: 2026-12-13
updated: 2026-12-14
last_modified_at: 2026-12-14
permalink: /2026/12/13/al-exal-quantile-calibration/
theme: Quantile calibration
tags: [quantile-regression, calibration, model-comparison, bayesian-inference]
description: "I let the spread change with the predictor, then gave AL and exAL the same residual correction. How much was left to gain?"
excerpt: "Getting one warning in twenty overall can hide a wrong slope. I compared scale estimates, residual adjustments, and their cost on fresh data."
image: /public/images/blog/al-exal-quantile-calibration/social.png
stylesheet: /public/css/al-exal-quantile-calibration.css
math: true
---

<div class="al-exal-note" markdown="1">

I wanted a threshold that would give me one warning in twenty. I could get the right number of warnings overall and still issue most of them at one end of the predictor range. What would I have to change about the fitted line to put the warnings in the right places?

In my first experiments I fitted a line, then moved it by the fifth percentile of its residuals. That brought the average close to 5%, but did not necessarily fix the slope. Here I ask a more demanding question: **how much does estimating the changing spread help by itself? Once AL gets that opportunity too, what does a corrected exAL fit still buy?**

{% include al_exal_figure.html name="warning-curves" width="900" height="700" mobile_height="860" alt="In two normal experiments, a globally corrected common-scale exAL fit is compared with global and standardized corrections of an estimated-scale fit. Only the varying-spread experiment has a strong conditional trend under the common-scale model." caption="Mean conditional hit probabilities over 400 training samples per panel. The blue curve fits common scale; gold and green use the same estimated affine scale. Green shading is the pointwise 95% range across fitted samples, not a confidence band for the mean. The generating conditions share predictor and normal draws." %}

## Where the warnings occur

A hit means $$Y\leq\widehat q(x)$$. Conditional on a fitted sample, its probability is

$$
h(x)=P\{Y\leq\widehat q(x)\mid X=x\}.
$$

For a fifth percentile I want $$h(x)=0.05$$, not merely an average near 0.05. Too few hits on the left and too many on the right can cancel. Averaging curves over training samples can hide another problem: an individual fit might be poor even when the mean curve is flat.

I therefore check both the curve and the **absolute conditional error**: the absolute difference from 5%, integrated over the predictor and then averaged over fits. Taking the absolute value after averaging would let the errors cancel again.

## A shift can also change the slope

I used two normal experiments. In both, $$X$$ is uniform on $$[-\sqrt 3,\sqrt 3]$$ and the conditional median is $$0.8x$$. One has constant spread; the other is

$$
\begin{aligned}
Y&=0.8X+(1+0.4X)Z,\\
Z&\sim N(0,1),\quad Z\perp X.
\end{aligned}
$$

In the second experiment the true fifth percentile is

$$
q_{.05}(x)=-1.64485+0.14206x.
$$

The median rises quickly, but the lower tail spreads downward as $$x$$ grows. Moving a fitted line vertically cannot correct a wrong slope. An adjustment proportional to the spread can:

$$
\begin{aligned}
&m(x)+b(1+kx)\\
&\qquad=(\beta_0+b)+(\beta_1+bk)x.
\end{aligned}
$$

For example, starting at the *median* line and using the true $$k=0.4$$, the multiplier $$b=-1.64485$$ changes the slope by $$-0.65794$$. That is algebra, not an estimated exAL result. In a fitted model I have to estimate both the multiplier and the spread.

A global correction lowers both ends equally. If the fitted line is too steep, which end needs more adjustment?

{% include al_exal_figure.html name="line-geometry" width="900" height="740" mobile_height="1000" alt="One prespecified training sample: the true fifth percentile, raw exAL line, global correction, and standardized correction. A separate panel compares the estimated relative spread with the true spread." caption="One training fit, chosen by its dataset ID before scoring. The global correction moves both ends equally; a standardized correction can move them by different amounts. Estimated spread is shown separately from the known generating spread." %}

The needed adjustment follows the gap to the target, not just the direction in which the noise grows.

## Why a quantile model can miss

For a residual $$u=y-a$$, **check loss** is

$$
\rho_\tau(u)=u\{\tau-\mathbf 1(u<0)\}.
$$

At $$\tau=0.05$$, falling below my proposed threshold costs 95 cents per unit; falling above costs five. For a continuous conditional distribution, the derivative of expected loss with respect to $$a$$ is $$F(a\mid x)-\tau$$. The balance point is the conditional quantile. This is the criterion in [Koenker and Bassett's quantile regression](https://doi.org/10.2307/1913643).

The asymmetric Laplace (AL) working density encodes that loss. With constant scale, unpenalized maximum likelihood gives the same coefficient minimizers as ordinary quantile regression (QR). If I let scale vary, AL instead gives more weight to observations with smaller fitted scale. It must also pay the log-scale term in the likelihood; I cannot choose weights without accounting for that term.

The [quantile-fixed extended AL family](https://doi.org/10.1214/25-BA1507), abbreviated exAL here, adds a shape parameter. Each candidate density still puts 5% of its own mass below its location. But fitting a misspecified density can favor a location where the *actual* probability is different. A model quantile restriction is not a guarantee about the data.

At zero shape exAL is AL. Away from zero its location score uses more than the observed residual's sign. That can help estimate a common movement of the distribution, but can also move the fit away from the check-loss optimum. A better in-sample likelihood need not mean a better fifth percentile on fresh data. Sampling error, prior shrinkage, approximate inference and numerical failure are separate sources of discrepancy.

A nonzero fitted shape is not, by itself, a reason to correct the location.

<details id="likelihood-details" markdown="1">
<summary>Likelihoods, weights, and the target</summary>

With $$e=y-m(x)$$ and $$s(x)=\sigma r(x)>0$$, AL has density

$$
f(y\mid x)=\frac{\tau(1-\tau)}{\sigma r(x)}
\exp\!\left\{-\frac{\rho_\tau(e)}{\sigma r(x)}\right\}.
$$

At fixed positive relative scales, unrestricted coefficient maximization is QR with weights $$1/r_i$$. Profiling the baseline scale gives

$$
\widehat\sigma=
\frac{\sum_i w_i\rho_\tau(e_i)/r_i}{\sum_i w_i}.
$$

Joint scale estimation still includes $$\sum_i w_i\log r_i$$. Positive predictor-dependent weights preserve the unrestricted population quantile target. In a restricted, misspecified regression class, they can change the best approximation.

Posterior means and penalized estimates do not inherit the sample QR identities. [Yu and Moyeed](https://doi.org/10.1016/S0167-7152(01)00124-9) introduce Bayesian AL regression; their method does not identify a posterior mean with an unpenalized maximum-likelihood fit.

If the response distribution has atoms, the quantile condition is the subgradient inequality $$F(a-\mid x)\leq\tau\leq F(a\mid x)$$. Neither a unique sample minimizer nor exactly 5% empirical hits is assured with ties.

</details>

## Correct the residuals, not just the average

For the same fitted signal $$\widehat m$$, I compared two adjustments. The global correction adds the fifth percentile of $$e_i=Y_i-\widehat m(X_i)$$ everywhere. The **standardized correction** first divides each residual by its estimated positive relative scale:

$$
\begin{aligned}
\widehat b&=\widehat Q_{.05}\{e_i/\widehat r(X_i)\},\\
\widehat q_S(x)&=\widehat m(x)+\widehat r(x)\widehat b.
\end{aligned}
$$

Why might that work? Suppose $$Y=\ell(x)+r(x)Z$$ with a common innovation distribution, and the working signal is $$m(x)=\ell(x)+r(x)a$$. Standardizing leaves $$Z-a$$ at every predictor value. Its fifth percentile supplies exactly the missing multiplier.

That is sufficient structure, not a consequence of knowing the scale. The gap between the target and the fitted signal must be proportional to the scale. Changing standardized shape, a missing nonlinear predictor, or a bad scale estimate can break the argument.

I gave AL and exAL exactly the same correction choices. For affine-scale unpenalized AL, zero can already minimize the standardized correction objective: the direction $$r(x)=1+kx$$ lies inside the fitted location space. That control prevents me from crediting exAL for an option I withheld from AL.

<details id="calibration-details" markdown="1">
<summary>Which residual quantile, and which objective?</summary>

I use the lower weighted quantile: the first sorted residual whose cumulative normalized weight reaches $$\tau$$. Equal weights are the default. Ties remain ties.

Standardization estimates a pooled residual hit condition. To minimize calibration check loss specifically along the proportional direction, the weights instead become $$w_i\widehat r_i$$, because positive homogeneity gives

$$
\rho_\tau(e_i-b\widehat r_i)
=\widehat r_i\rho_\tau(e_i/\widehat r_i-b).
$$

I retain that risk-weighted variant as a secondary procedure, not a replacement chosen after seeing the scores. With constant relative scale, global, standardized and risk-weighted corrections coincide. Multiplying every relative scale by a positive constant divides the multiplier by that constant and leaves predictions unchanged.

For same-sample unpenalized constant AL, zero minimizes the global-shift objective. For affine-scale AL, zero minimizes the standardized objective when the relative scale is in the location design span. The same residual-sign condition also admits zero for the global shift. Nonunique minimizers can give slightly different lines with identical objective values. These arguments need not apply to held-out corrections, Bayesian estimates, or log-scale directions outside that span.

A two-parameter correction $$m(x)+a+b\widehat r(x)$$ with nonconstant affine $$\widehat r$$ spans every straight line. Minimizing unpenalized check loss on the same calibration sample then recovers QR's minimizer set, not a distinct improvement over QR. With constant scale the two coefficients are unidentified; with log scale the correction expands the location class instead.

</details>

## Give AL the same opportunity

For the new comparison I generated 400 independent samples of 500 observations per normal design, sharing predictor and innovation draws between the two scale conditions. I fitted constant and estimated affine scales in both working families, with the same support and positivity bounds. Corrections used the training sample; scores integrated over fresh observations from the known generating law.

Every estimated-scale row fits its own scale. I kept raw, global, standardized and risk-weighted versions, rather than picking the best adjustment afterward. Direct QR and simpler distributional fits supply additional checks.

In the maximum-likelihood comparison, estimating scale within AL lowered mean total loss from 0.10397 to 0.10390. Switching to raw varying-scale exAL then made it worse: 0.10571. Standardizing its residual correction brought it down to 0.10377. Much of that last step repaired the cost of switching likelihoods; it was not all a gain over AL.

Against **standardized varying-scale AL**, standardized exAL saved 0.000133 in mean total loss. The paired 95% interval was 0.000091 to 0.000177. That is **0.128% of AL's total loss**, or **17.4% of its excess loss**. The AL correction left its fit unchanged to numerical precision, as the objective argument predicts.

<div class="al-exal-table" role="region" aria-labelledby="primary-risk-caption" tabindex="0">
<table class="al-exal-risk-table">
  <caption id="primary-risk-caption">Varying normal spread: 400 samples, maximum likelihood</caption>
  <colgroup><col class="method-column"><col><col><col></colgroup>
  <thead><tr><th scope="col">Fit</th><th scope="col">Total loss</th><th scope="col">Excess<br>&times; 1,000</th><th scope="col">Abs. hit error<br>(pp)</th></tr></thead>
  <tbody>
    <tr><th scope="row">QR / constant AL</th><td>0.10397</td><td>0.830</td><td>1.09</td></tr>
    <tr><th scope="row">Varying AL</th><td>0.10390</td><td>0.762</td><td>1.04</td></tr>
    <tr><th scope="row">Raw varying exAL</th><td>0.10571</td><td>2.575</td><td>2.40</td></tr>
    <tr><th scope="row">exAL + global shift</th><td>0.10406</td><td>0.920</td><td>1.15</td></tr>
    <tr><th scope="row">exAL + scaled shift</th><td>0.10377</td><td>0.629</td><td>0.94</td></tr>
    <tr><th scope="row">Gaussian + scale</th><td>0.10354</td><td>0.406</td><td>0.76</td></tr>
  </tbody>
</table>
</div>

Here, "scaled shift" is the standardized-residual correction, not the risk-weighted version. AL's raw and standardized rows coincide. The fitted Gaussian location-scale model has lower mean loss than any of these AL or exAL procedures. Its distributional form matches this simulation; it is a fitted competitor, not the oracle. I would not turn this normal-data result into a general recommendation to assume normal tails.

I repeated the comparison on the same samples with variational Bayesian working models, taking the posterior-mean signals and then making the same adjustments. Corrected exAL saved 0.000102 relative to corrected AL, with a paired 95% interval of 0.000063 to 0.000142: **0.098% of total loss**, or **13.8% of excess loss**. Here AL's correction need not vanish, because a posterior mean is not an unpenalized QR solution. These are results for particular approximate point estimators, not a claim about exact posterior inference.

The MCMC cross-checks did not establish adequate mixing for exAL, so this comparison does not validate its posterior uncertainty.

{% include al_exal_figure.html name="paired-gains" width="900" height="540" mobile_height="850" alt="Paired improvements in fresh-data check loss from estimating AL scale, correcting exAL, and comparing the two standardized fits. Positive differences favor the second procedure; intervals cross a visible zero reference when the evidence is inconclusive." caption="Methods are compared on the same training datasets. Positive gains mean lower fresh-data loss. Intervals resample whole dataset IDs together, retaining the pairing; they are not posterior intervals or prediction intervals." %}

**Total loss** is the bill I would actually pay. **Excess loss** subtracts the unavoidable bill from using the true fifth percentile. A large percentage of a small excess can correspond to a small change in total loss. I report both, and keep conditional hit error beside them rather than treating loss as a complete calibration check.

<details id="comparison-details" markdown="1">
<summary>Matched controls and numerical checks</summary>

<div class="al-exal-table" role="region" aria-labelledby="ml-controls-caption" tabindex="0">
<table class="al-exal-controls-table">
  <caption id="ml-controls-caption">ML: all matched varying-normal controls, 400 samples</caption>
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

The decomposition follows one specified path: constant AL to varying AL, then raw varying exAL, then standardized varying exAL. The three paired changes sum to the end-to-end change for each shared dataset. A different path can assign different credit to scale and likelihood; I do not treat the attribution as unique.

I also checked the ML procedures with a fixed half-sample split, twofold out-of-fold corrections followed by a full refit, and an independent calibration sample of 500. All used the same 400 original datasets. Split and cross-fitted exAL had larger advantages over their matched AL controls, but higher absolute loss than same-sample exAL. A better relative comparison did not make them better procedures here. Independent calibration spent 500 extra observations per dataset; its change in exAL loss was unresolved. None of these checks supplies a conformal guarantee. I did not repeat this policy panel for the variational estimates.

AL uses profiled baseline scale and weighted QR inside a search over affine scale. exAL uses a normalized observed-data density, multiple starts on both sides of zero shape, and the nested AL candidate. A numerical optimizer's stopping criterion is not proof of a global maximum. Positivity is checked over the full predictor support, not just observed rows.

Every primary ML comparison retains all 400 dataset pairs. One of 400 Student-reference fits in the varying-normal design did not converge; I excluded that reference fit, not its primary pair. Its mean is not used in the main table.

For each fitted sample I integrate the known conditional risk and hit probability before averaging samples. The absolute hit error is integrated before averaging as well. I check numerical integration at two resolutions, the true quantile's zero excess loss, and the identity between total and oracle-plus-excess loss. Gain intervals use 10,000 paired resamples of dataset IDs. The predeclared two-panel primary comparison uses 97.5% intervals in addition to the descriptive 95% intervals.

</details>

<details id="inference-details" markdown="1">
<summary>What the variational estimates represent</summary>

The Bayesian working models use matched priors on their shared parameters:
independent $$N(0,10^2)$$ location coefficients, including the intercept,
and an inverse-gamma baseline scale with shape and rate both 1.
The affine multiplier is $$1+kx$$, with $$k$$ uniform on $$[-0.57,0.57]$$.
Those bounds ensure positive scale throughout the declared predictor support.
The additional exAL shape has a standard Cauchy prior truncated to its
quantile-specific admissible domain; AL fixes it at zero.

I use a structured mean-field variational approximation and take its
posterior-mean signal, then apply the stated residual adjustment. This is
not the quantile of a posterior predictive mixture. The relative multiplier
is averaged under the fitted approximation and kept separate from the
baseline scale. A log-scale model would require averaging the exponential,
not exponentiating the mean coefficient.

I start quadrature at 48 nodes, check refinement at tolerance 0.001, and allow
up to 1,536 nodes. Convergence and grid warnings are separate checks.
An unresolved fit is not silently replaced with AL. These controls check
numerical resolution, not whether a variational approximation matches the
exact posterior.

<div class="al-exal-table" role="region" aria-labelledby="vb-controls-caption" tabindex="0">
<table class="al-exal-controls-table">
  <caption id="vb-controls-caption">VB: all matched varying-normal controls, 400 samples</caption>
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

All 3,200 primary variational fits passed the convergence and grid checks. Independently doubling the accepted grids for 48 preselected fits also passed; the largest fitted-signal change was below one millionth of a response standard deviation. The primary corrected-versus-corrected 97.5% paired intervals were 0.000085 to 0.000185 for maximum likelihood and 0.000058 to 0.000148 for the variational estimates. The wider intervals account for the two predeclared primary comparisons; other comparisons are descriptive.

I ran four MCMC chains for each of 48 base fits on 12 preselected datasets. My targets were rank-normalized R-hat below 1.01 and bulk and tail effective sample sizes above 400. Only 22 fits met all targets, and none of the exAL fits did. The largest R-hat was 1.13. I therefore cannot use this run as an accuracy standard for the exAL variational approximation. Direct population scoring still evaluates the point procedure actually computed; it does not establish that its approximate posterior is accurate.

A separate weaker-prior check used the same 12 datasets, with coefficient priors $$N(0,100^2)$$ and baseline-scale prior inverse-gamma(0.1, 0.1). All 48 fits passed the numerical checks. This small subset is not another 400-sample replication or evidence of prior robustness across the full panel.

</details>

## When the correction is the wrong move

A correction spends information estimating another quantity. If the original fit is already close, that can cost precision. And when the standardized error distribution changes with the predictor, one residual percentile is no longer the missing adjustment everywhere.

{% include al_exal_figure.html name="repair-limits" width="900" height="900" mobile_height="1600" alt="Prespecified secondary experiments compare raw, global, and standardized fits under additive errors, correctly specified exAL errors, and predictor-dependent error shape. The changing-shape case tests a failure of the proportional-gap assumption." caption="Separate data-generating laws are kept separate: losses in different response distributions are not a pooled ranking. The changing-shape experiment deliberately violates a common standardized error law. A noisy loss contrast cannot establish that the assumption holds." %}

I generated 200 additional samples for each of four checks, comparing corrections within the same fitted affine-scale exAL model. With additive Laplace errors, the global shift had lower mean loss than the standardized adjustment: excess loss increased from 1.377 to 1.536, in units of loss &times; 1,000. With data actually generated from varying-scale exAL, standardization increased mean total loss by 0.000087, with a paired 95% interval of 0.000034 to 0.000140. Correct specification supplied no displacement that needed repairing in the population; estimating a correction still introduced sampling variation.

For a more direct failure, I reversed a skewed innovation at $$x=0$$. Its variance stayed the same, but its lower-tail shape changed. The true fifth percentile has a jump there. A straight line plus an affine-scale correction cannot reproduce that jump, and the standardized fit's mean absolute conditional error remained 4.51 percentage points. The fourth check used a quadratic spread that the fitted affine scale could not represent. A lower loss than the raw fit did not make its conditional curve satisfactory.

The failure case is not evidence that heteroskedasticity always damages exAL. It asks whether the required proportional gap is present. Estimating a positive scale does not make that assumption true.

## Uncertainty has to include the adjustment

An interval for an unknown fifth percentile is not an interval for the next response. A residual adjustment changes a point estimator; it does not turn its original posterior draws into a calibrated posterior.

For iid pairs, a full case bootstrap must repeat coefficient, scale and shape estimation, start selection, and the residual correction inside every resample. When the same rows supply both stages, their resampling weights must be shared. Independent training and calibration samples instead need separate resampling. Holding either fitted stage fixed answers a different question.

I checked full refits on 100 of the same varying-normal training datasets, using 399 case resamples each and extending five preselected cases to 999 draws to check interval endpoints. This is a separate, smaller experiment than the 400-dataset loss comparison, not a validation of Bayesian posterior uncertainty.

The fits completed, but two AL endpoints did not settle within my prespecified tolerance. I am therefore withholding a comparative coverage claim from this run. A stable point-risk comparison and a stable interval calculation are separate requirements.

<details id="uncertainty-details" markdown="1">
<summary>What the loss intervals do not establish</summary>

The full case run and endpoint extensions completed without failed fits, and independent checks reproduced the resampling streams and interval calculations. However, in two of the five extended datasets an AL endpoint moved by more than 0.05 local response standard deviations when I increased the draws from 399 to 999. The largest change was 0.070. Raw and standardized AL coincide here, so each endpoint appears in both procedure rows.

That exceeded the tolerance I chose before looking at coverage. I have not reported a coverage-and-width ranking from this experiment. This is finite-bootstrap endpoint instability, not proof that a method has poor coverage. More stable endpoints alone would not establish a general coverage guarantee either.

The intervals on mean paired loss describe simulation uncertainty across independent training datasets. They do not estimate pointwise quantile coverage. [Rubin's Bayesian bootstrap](https://doi.org/10.1214/aos/1176345338) gives observations Dirichlet weights, but citing it is not a coverage result for a two-stage procedure. Nor does misspecified AL posterior uncertainty automatically have the right frequentist spread; [Yang, Wang and He](https://doi.org/10.1111/insr.12114) examine that separate problem.

</details>

## What I would keep

At $$x=-1$$ and $$x=1$$, the globally corrected common-scale exAL fit gave mean fresh-data hit probabilities of 1.11% and 8.74%. Estimating the affine scale and standardizing the correction brought them to 5.07% and 5.05%. Those are close averages, not a promise about every fitted sample: the mean absolute conditional error was still 0.94 percentage points.

For a single tail I would start with QR and a plausible scale model. Varying-scale AL was already a strong control here; Gaussian location-scale fitting was stronger under normal truth. Corrected exAL earned a small additional gain over matched AL, but also lost in some of the other experiments. I would keep it only if that incremental improvement survived an appropriate evaluation, with the raw fit retained and the whole correction included in the uncertainty calculation.

For a real forecast I would learn any correction only from predictions whose outcomes were already available, then check a later period separately by horizon. The experiments here use independent pairs, not a rolling forecasting system. My [note on checking quantile forecasts]({{ '/2025/12/04/checking-quantile-forecasts/' | relative_url }}) covers that timing distinction.

## References

- Koenker, R., and Bassett, G. (1978). Regression quantiles. [Econometrica](https://doi.org/10.2307/1913643).
- Yu, K., and Moyeed, R. A. (2001). Bayesian quantile regression. [Statistics & Probability Letters](https://doi.org/10.1016/S0167-7152(01)00124-9).
- Yan, Y., Zheng, X., and Kottas, A. (2026). A new family of error distributions for Bayesian quantile regression. [Bayesian Analysis](https://doi.org/10.1214/25-BA1507).
- Yang, Y., Wang, H. J., and He, X. (2016). Posterior inference in Bayesian quantile regression with asymmetric Laplace likelihood. [International Statistical Review](https://doi.org/10.1111/insr.12114).
- Rubin, D. B. (1981). The Bayesian bootstrap. [Annals of Statistics](https://doi.org/10.1214/aos/1176345338).

</div>

<script src="{{ '/public/js/al-exal-quantile-calibration.js' | relative_url }}" defer></script>
