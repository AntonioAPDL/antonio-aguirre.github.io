# AL/exAL Quantile Calibration Note

Revision: December 14, 2026. Original publication date: December 13.
URL: /2026/12/13/al-exal-quantile-calibration/
Source: _posts/2026-12-13-al-exal-quantile-calibration.md

## Scope And Release

The clarity/coverage revision starts at production 76e8988 on the separate
review/al-exal-clarity-coverage-20261214 branch. Release through main only
after numerical reconciliation, production build and browser checks pass.
Do not promote the separate algorithm branch.

The article uses the same primary ML/VB datasets and fitted results as the
previous revision. The public website has no R/private-repository dependency.
Private computation, fits, datasets and detailed protocols remain outside
the website tree. Only display assets and the approved public-value fixtures
belong in this change.

## Editorial And Visual Changes

- Plain title and headings replace warning/payment/competition framing.
- Definitions precede procedures; procedures precede the explanatory figure.
- Two figure families replace four: quantile-corrections and correction-limits.
  Each has local light/dark desktop/mobile SVGs; social.png is 1200x630.
- Earlier figure assets remain byte-identical, unreferenced compatibility
  targets, and prior section IDs have zero-height aliases. Old full-size and
  deep links keep working without adding old displays to the article.
- Example 0000 is unchanged and was selected before scoring. Its probability
  panel is computed from the known Gaussian CDF at the same fitted lines.
  It is not a mean curve and neither fitted curve is exact.
- The large raw-exAL correction no longer compresses the fair AL comparison
  onto an unreadably wide gain axis. A compact table and paired interval
  report the result directly.
- The correctly specified counterexample retains its paired loss interval
  in prose; its nearly overlapping average curves are not an extra panel.
  The limitations figure focuses on the changing-shape failure.
- Primary ML comparisons stay visible. The qualified variational result,
  complete controls, priors and numerical checks are optional methods.
- Coverage has its own visible section. The article distinguishes 5%
  conditional calibration, 95% intervals for the true fifth percentile,
  future-response intervals and simulation uncertainty.
- compact_header and reading_time_main/reading_time_methods are opt-in
  metadata. Other posts retain their original defaults. Native disclosures,
  keyboard-scrolling tables, themes and print restoration are preserved.

## Unchanged Scientific Evidence

The primary study has 400 independent paired Gaussian datasets per condition,
n=500 and tau=.05. ML and VB reuse those SAME datasets. All estimated-scale
models fit their own positive affine relative multiplier on the full support.

Corrected exAL saves 0.128% of corrected AL total risk in ML and 0.098% in
the defined variational point procedure. Excess-risk percentages are 17.4%
and 13.8%; do not substitute one denominator for the other. The fitted
Gaussian comparator is stronger under Gaussian truth, not an oracle.

Positive scale alone does not establish a proportional quantile displacement.
Same-sample unpenalized affine AL has a minimizing zero standardized shift
when the relative scale is in its location-design span. Posterior means need
not share this sample identity. Shared-scale comparisons and separately
estimated scales answer different questions.

The MCMC run still does not validate the exAL variational posterior: 22/48
base fits met all mixing targets, none exAL. Grid convergence and clean
replay are numerical checks, not posterior accuracy. Do not remove this
limitation when publishing point-risk or bootstrap results.

Retain the correctly specified exAL correction cost and changing-shape
failure. Do not select examples/corrections by favorable results.

## Coverage Extension And Reporting

The original case-bootstrap study is preserved unchanged. It used 399
resamples on 100 IDs and extended five to 999. Of 75 endpoint checks,
71 passed and four failed: two distinct AL lower endpoints, duplicated
across raw and standardized AL. None of the 75 containment decisions changed.

A separate frozen extension replays the same case-index streams, extends
all 100 IDs to 1,999 case draws, and extends fixed IDs 0..9 to 4,999.
The older bootstrap used NumPy 2.0.2/SciPy 1.13.1; every new interval uses
the primary study's NumPy 2.3.5/SciPy 1.17.0, including refitted prefixes.
Do not mix older fitted values into the new panel. The environment correction
and adoption checks are documented privately; the old result stays unchanged.
The entire ML procedure is refitted. Every required draw, optimizer-start
failure and invalid result must remain accounted for. No selective
replenishment, tolerance relaxation or favorable-method-only denominator.

Report counts/denominators, mean widths and coverage-estimate uncertainty.
The endpoint tolerance stays .05 local response SD. If the additional
stability check fails, results must be marked exploratory; publication of
descriptive counts is not a validated superiority or general coverage claim.
The new evidence never rewrites the original failed check.

The completed extension has 229,900 valid resampling groups: 100 datasets
with 1,999 draws, plus 3,000 additional draws on each of ten fixed datasets.
All fitted records use the primary-study environment; no older fits were
aggregated. Four unsuccessful optimizer starts remained accounted for;
no required full refit was invalid or omitted.

The additional stability check passed 149/150 comparisons. One QR lower
endpoint at x=-1 moved 0.102 local response SD, beyond the unchanged .05
tolerance. A separate unadjusted exAL interval at x=0 changed containment
despite meeting that tolerance. The public status is therefore exploratory,
not validated coverage or a settled ranking. AL raw/standardized predictions
agree within 8.1e-14 and share a display row. An independent audit reconstructed
all resampling identities, endpoints, widths, counts, Wilson ranges and
release flags; four fixed new draws also passed clean full-refit replay.

The approved coverage fixture records actual status and independently
audited numerical cells. It is generated only after the extension and audit
finish. CI must reject unfinished markers, a missing fixture, inconsistent
status, unsupported numbers or conflation with posterior uncertainty.

## Verification

The private clarity_revision directory contains the frozen plan, extension
runner, raw results, tests, all-record audit, figure generator and claim
reconciliation. The original study remains reproducible separately.

Public CI checks:
- python3 scripts/check_site_integrity.py
- python3 scripts/check_blog_quality.py
- python3 scripts/check_blog_code_blocks.py
- python3 -m unittest discover -s tests -p 'test_*.py'
- node --test tests/demo_plot_axes.test.cjs
- bundle exec jekyll build --trace
- git diff --check

Verify 1440/768/390/360 px in both themes, all local assets and mathematical
expressions, native keyboard behavior, no-JS fallback and actual print PDF.
Check canonical/feed/sitemap/listing metadata, the unchanged bodies of other
posts, private-file exclusion, deployed body and source/asset hashes.

Public fixtures use stable procedure/caption IDs rather than prose wording
or table positions. Every retained reference must be cited in the body.
The original article URL and date must not change.

Final local review passed the pinned Ruby/Bundler production build, all
public site gates, independent mathematical/numerical checks, all eight
viewport/theme combinations, all eight no-JavaScript combinations,
keyboard interactions, print-state restoration and offline export. Existing
post bodies and legacy asset hashes were checked against the baseline.
The scientific endpoint-stability result remains exploratory as stated above;
passing the website checks does not override that limitation.
