# AL/exAL Simulation Note

Published December 13, 2026 at `/2026/12/13/al-exal-quantile-calibration/`.
Source: `_posts/2026-12-13-al-exal-quantile-calibration.md`.

The post reports exploratory simulation comparisons of AL/direct QR, exAL,
and residual calibrations. Keep the distinctions between marginal and conditional
hits, total and excess loss, and point estimation and interval coverage. The
two-parameter/QR identity concerns unpenalized point estimation with the stated
affine scale. It is not a general result for arbitrary calibration models.

The five figures have light/dark and desktop/mobile SVG variants. The article
alone loads `public/css/al-exal-quantile-calibration.css` through the optional
stylesheet hook in `_includes/head.html`. Its social image is 1200 x 630 pixels.
No other post needs the stylesheet or figure include.

The original inputs, seeded reconstruction scripts, and numerical audit remain
in the ignored `local_audit_reports/AL_exAL_blog_kit/review/` directory. Do not
copy raw CSVs, analysis code, or handoff instructions to public assets. Only
article text and display assets are published. The five references are each
cited in the body; avoid expanding the bibliography without a corresponding use.

Checks before publication:

```bash
python3 scripts/check_blog_quality.py
python3 scripts/check_blog_code_blocks.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/demo_plot_axes.test.cjs
bundle exec jekyll build --trace
```

`tests/test_al_exal_article.py` checks the publication metadata, references,
figure assets, verified calibration table, scientific qualifications, and
private/public boundary. Numerical reconstruction and browser evidence are
kept locally with the audit. Browser checks cover 1440, 768, 390, and 360 px
in both themes, equation/table fit, image switching, and reference articles.
