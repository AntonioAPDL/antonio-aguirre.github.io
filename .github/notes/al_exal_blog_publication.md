# AL/exAL Simulation Note

Published December 13, 2026 at `/2026/12/13/al-exal-quantile-calibration/`.
Source: `_posts/2026-12-13-al-exal-quantile-calibration.md`.

The post reports exploratory working-likelihood comparisons of AL/direct QR,
Bayesian AL posterior-mean lines, exAL maximum likelihood, and residual
calibrations. Keep the distinctions between marginal and conditional
hits, total and excess loss, and point estimation and interval coverage. The
two-parameter/QR identity concerns unpenalized point estimation with the stated
affine scale. It is not a general result for arbitrary calibration models.

The five figures have light/dark and desktop/mobile SVG variants. The opening
figure labels x = -1, 0, +1 and uses a dotted target distinct from the dashed
varying-scale curve. The article
alone loads `public/css/al-exal-quantile-calibration.css` through the optional
stylesheet hook in `_includes/head.html`. Its social image is 1200 x 630 pixels.
No other post needs the stylesheet or figure include. Optional material uses
six native disclosures; the article-only print script opens them for printing
and restores their previous states afterwards. The article's small themed SVGs
load eagerly so printing from either theme includes every figure. Print CSS
uses light figures and hides navigation controls.

The new propagation diagnostic uses 400 Laplace samples of 500 observations,
399 shared weight draws each, and a one-step common-shift slope approximation,
not full weighted exAL refits. At x = 0, equal residual weights cover 77/400,
fixed slopes with random residual weights 374/400, and both stages 377/400.
Do not describe these bootstrap intervals as ordinary exAL posterior intervals
or as a general coverage guarantee. The QR comparator uses full weighted
refits. Unadjusted Bayesian AL intervals use numerical integration, not the
bootstrap, and are not a comparison with sandwich-adjusted Bayesian AL.

The original inputs and initial audit remain in the ignored
`local_audit_reports/AL_exAL_blog_kit/review/` directory. The revision package,
complete rerun, and independent checks are in
`local_audit_reports/AL_exAL_working_likelihood_v2/`. Do not
copy raw CSVs, analysis code, or handoff instructions to public assets. Only
article text and display assets are published. The seven references are each
cited in the body; avoid expanding the bibliography without a corresponding use.

Checks before publication:

```bash
python3 scripts/check_blog_quality.py
python3 scripts/check_blog_code_blocks.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/demo_plot_axes.test.cjs
bundle exec jekyll build --trace
```

`tests/test_al_exal_article.py` checks the publication metadata, exact expected
DOIs and body citations, figure assets, calibration and matched-estimator
tables, uncertainty counts and widths, pointwise coverage, qualifications, and
private/public boundary. Numerical reconstruction and browser evidence are
kept locally with the audit. Browser checks cover 1440, 768, 390, and 360 px
in both themes, collapsed/expanded and print states, keyboard access,
equation/table fit, image switching, and reference articles. Numeric assertions
use stable caption IDs rather than table positions.
