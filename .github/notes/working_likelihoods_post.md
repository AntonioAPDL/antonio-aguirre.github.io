# Working Likelihoods Essay

Published source: _posts/2026-12-14-some-thoughts-on-building-better-working-likelihoods.md
URL: /2026/12/14/some-thoughts-on-building-better-working-likelihoods/
Publication date: December 14, 2026. Author metadata: Antonio de León.

## Content And Scope

This is a standalone essay, not a replacement for the December 13 AL/exAL
simulation article. Its exact title, first-person prose, qualifications and
ending come from the supplied article. No implementation prompt, editorial
notes, numerical study, package promotion or novelty claim is published.

Adaptation is limited to native Kramdown inline-math delimiters, four aligned
display-equation layouts and the house-style References section. All eleven
references are used in the body; no additional general reading is appended.
The private fidelity audit compares the complete prose and mathematical
content with the attachment, ignoring only those layout changes.

The native post layout supplies typography, themes, metadata, navigation,
index and feed integration. No global CSS, templates or existing post sources
are changed by this addition. The site has tag labels, not tag archive pages.

## Scientific Review

- AL check-loss equivalence is stated for an intercept and common scale;
  the conditional/regression claim retains correct-specification limits.
- exAL attribution uses Yan, Zheng and Kottas, not an earlier two-author draft.
- Nested families order achievable population log likelihood, not quantile
  accuracy or held-out scores. Joint location/scale/shape fitting is qualified.
- Standardized displacement is an assumption, not a universal exAL bias claim.
- Positive scale weights for dollar loss and inverse-scale information weights
  answer different questions. The correction objectives condition on fitted
  locations and scales; neither supplies a general calibration guarantee.
- Posterior concentration, sandwich uncertainty, estimation of the correction
  and future-response coverage remain distinct. Random-weight refitting is a
  possible method, not a claim of universal interval validity.

Reference verification used the original papers, publisher abstracts and
author/institutional repositories: Gneiting; Dimitriadis/Fissler/Ziegel;
Yan/Zheng/Kottas; White; Komunjer; Machado/Santos Silva (residual-regression
objective); Newey/Powell; Sriram/Ramamoorthi/Ghosh; Kleijn/van der Vaart;
Sriram's sandwich correction; and Lyddon/Holmes/Walker. DOI resolver access
was inconsistent in the audit client; primary repositories supplied the
relevant text without substituting unrelated references.

## Acceptance Checks

Run the normal site integrity, blog quality, code-block, Python/JavaScript
tests and pinned Ruby 3.3.4 / Bundler 2.5.23 production build. Confirm exactly
one essay entry in the Blog index, both Atom feeds and sitemap. Inspect
1440/768/390/360 px in both themes, with no duplicate H1, visible math markup,
MathJax errors or equation/page overflow. Compare every existing post source
with the pre-essay commit. Deployment verification is separate from local QA.

Local acceptance passed: the pinned production build, all public gates,
eight viewport/theme browser cases, MathJax rendering and overflow checks,
unique index/feed/Atom/sitemap discovery, private-file exclusion and complete
text-fidelity comparison. All sixteen pre-existing article sources matched
commit 5b7248a byte-for-byte, including the revised AL/exAL article. The only
new website files are this note, the post and its focused regression tests.
