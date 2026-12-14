# AL/exAL Estimated-Scale Note

Review revision: December 14, 2026. The original publication date, author and
URL remain unchanged: `/2026/12/13/al-exal-quantile-calibration/`.
Source: `_posts/2026-12-13-al-exal-quantile-calibration.md`.

## Release State

Prepared and verified on `review/al-exal-estimated-scale-20261214` in a separate
worktree. Antonio authorized publication on December 14, 2026. Release this
revision through the production `main` branch after the final checks; preserve
the existing canonical URL and feed entry. Do not create a second post or
promote the separate algorithm branch. The scientific limitations below remain
part of the published article.

## Scientific Scope

The question is the incremental value of a standardized residual correction
after BOTH AL and exAL estimate relative scale. The primary study uses 400
fresh matched Gaussian dataset pairs, n=500, tau=.05. Constant and affine
scale are fitted in both conditions. ML and variational point procedures use
the same datasets. The latter is not an exact-posterior or predictive-mixture
quantile comparison.

Keep these distinctions:

- A common-scale likelihood followed by a known-scale correction is NOT joint
  scale estimation. The old table is retired, not relabeled.
- The ML fair-pair saving is 0.128% of total loss; 17.4% is its excess-loss
  reduction. The fitted Gaussian competitor is stronger under Gaussian truth.
- Standardized and risk-weighted residual quantiles solve different
  objectives. Constant-scale corrections coincide.
- For same-sample unpenalized affine AL, zero admits a minimizing standardized
  AND global correction when the relative scale lies in the location-design
  span. Check objectives and nonunique minimizers; posterior means need not
  have these identities.
- Separately fitted scales mix likelihood and scale-estimation changes.
  Shared frozen-scale comparisons are distinct controls.
- A flat average hit curve does not certify each fit. Absolute conditional
  error is calculated before averaging training samples.
- Paired loss intervals, pointwise quantile coverage and future-response
  intervals are different. Never relabel the old one-step 77/374/377 example
  as full-refit uncertainty for this new procedure.
- Correction can hurt. Retain the raw fit and do not choose corrections
  after scoring. Numerical convergence is not an inferential guarantee.

Four secondary designs have 200 fresh samples each. An ML-only calibration
policy study uses all 400 varying-normal IDs with split, cross-fit/refit and
independent-calibration controls. The last spends 500 EXTRA observations per
ID. The headline is same-sample calibration, not a conformal guarantee.
Full-refit intervals, MCMC and approximation accuracy have separate checks;
preserve the qualifications reported in the article and private evidence.

The four-chain MCMC audit completed 192 chains but only 22/48 fits met all
mixing targets; none of the exAL fits did. It is not an exact-posterior
validation of the variational result. Full case refits used 100 datasets,
399 resamples each, with five cases extended to 999. No fits failed, but
four method/point checks (two distinct endpoints because AL rows coincide)
exceeded the prespecified 0.05-local-SD endpoint tolerance. Comparative
coverage/width claims are intentionally withheld. Do not reinstate a table
of appealing raw percentages without resolving that gate.

## Private Evidence

The private sibling `local/src/al-exal-estimated-scale-20261214/` contains
separate `analysis/`, `bayes/`, `policies/`, `uncertainty/`,
`editorial/`, `figures/` and `qa/` deliverables. It includes frozen
protocols, environments, raw-fit hashes, diagnostics, independent replays,
old-to-new/source-to-claim ledgers and a one-command reproduction entry point.

Only the post and display assets belong in production. No R installation,
private repository, archive or fitted-data CSV is a public build dependency.
Jekyll previously copied `tests/` publicly; it is now explicitly excluded
so provenance/privacy guard source remains repository-only.

Five references remain, each used in the body. The retired two-step and
loss-likelihood-bootstrap references did not establish this procedure's
coverage. Keep published literature, algebra and numerical evidence distinct.

## Presentation And Checks

Four new figure families replace the five old ones: `warning-curves`,
`line-geometry`, `paired-gains` and `repair-limits`. Each has local
light/dark and desktop/mobile SVGs. The social image remains 1200 x 630.
One-fit geometry uses dataset 0000, selected before scoring.

The post alone loads the scoped stylesheet and print helper. Five native
disclosures contain derivations, controls, inference and interval details.
Printing expands/restores them idempotently, uses eagerly loaded light
figures and hides navigation overlays. Wide tables scroll within labeled
keyboard-focusable regions.

Article regression tests replace obsolete exact-number guards with stable
caption IDs, fresh risks/gains/denominators, hit claims, scientific limits,
privacy and identity checks. Existing math/theme/print safeguards remain.
Statistical fitting is not added to public CI.

```bash
python3 scripts/check_site_integrity.py
python3 scripts/check_blog_quality.py
python3 scripts/check_blog_code_blocks.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/demo_plot_axes.test.cjs
bundle exec jekyll build --trace
git diff --check
```

Private QA uses Ruby 3.3.4/Bundler 2.5.23 and checks canonical/feed/sitemap
identity, unchanged unrelated posts, private-file exclusion and all assets.
Browser coverage: 1440/768/390/360 px in both themes, disclosure and keyboard
behavior, real theme switching, MathJax, table scrolling, print lifecycle/PDF
and no-JavaScript fallback. The exported local review is not a deployment.
