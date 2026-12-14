"""Guard the reviewed estimated-scale note without depending on private analyses."""

from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import yaml


ROOT = Path(__file__).resolve().parents[1]
POST = ROOT / "_posts/2026-12-13-al-exal-quantile-calibration.md"


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.table, self.row, self.cell = [], None, None, None
        self.by_caption, self.caption_id = {}, None
        self.regions, self.headings = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("role") == "region":
            self.regions.append(attrs)
        if tag == "table":
            self.table = []
        elif tag == "caption":
            self.caption_id = attrs.get("id")
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in {"th", "td"} and self.row is not None:
            self.cell = []
            if tag == "th":
                self.headings.append(attrs)

    def handle_data(self, value):
        if self.cell is not None:
            self.cell.append(value)

    def handle_endtag(self, tag):
        if tag in {"th", "td"} and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.by_caption[self.caption_id] = self.table
            self.caption_id = None
            self.table = None


class ALExALArticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = POST.read_text()
        _, metadata, cls.body = cls.text.split("---", 2)
        cls.metadata = yaml.safe_load(metadata)
        cls.parsed = Tables()
        cls.parsed.feed(cls.body)

    def test_identity_and_revision_metadata(self):
        self.assertIs(self.metadata["published"], True)
        self.assertEqual(self.metadata["title"], "When a fifth percentile needs a different slope")
        self.assertEqual(self.metadata["date"], date(2026, 12, 13))
        self.assertEqual(self.metadata["updated"], date(2026, 12, 14))
        self.assertEqual(self.metadata["last_modified_at"], self.metadata["updated"])
        self.assertEqual(self.metadata["permalink"], "/2026/12/13/al-exal-quantile-calibration/")
        self.assertFalse(self.metadata.get("noindex", False))
        self.assertIsNot(self.metadata.get("sitemap"), False)
        self.assertEqual(len(list((ROOT / "_posts").glob("*al-exal-quantile-calibration*"))), 1)
        self.assertFalse((ROOT / "_drafts/al-exal-quantile-calibration.md").exists())

    def test_each_retained_reference_supports_a_body_citation(self):
        body, references = self.body.split("## References", 1)
        entries = [line for line in references.splitlines() if line.startswith("- ")]
        expected = {
            "https://doi.org/10.2307/1913643",
            "https://doi.org/10.1016/S0167-7152(01)00124-9",
            "https://doi.org/10.1214/25-BA1507",
            "https://doi.org/10.1111/insr.12114",
            "https://doi.org/10.1214/aos/1176345338",
        }
        actual = set()
        for entry in entries:
            url = re.search(r"\((https://doi\.org/.+)\)\.$", entry).group(1)
            actual.add(url)
            with self.subTest(url=url):
                self.assertIn(url, body)
        self.assertEqual(len(entries), len(expected))
        self.assertEqual(actual, expected)

    def test_four_new_displays_have_all_valid_theme_and_viewport_variants(self):
        names = re.findall(r'include al_exal_figure.html name="([^"]+)"', self.body)
        self.assertEqual(names, ["warning-curves", "line-geometry", "paired-gains", "repair-limits"])
        for name in names:
            for theme in ("light", "dark"):
                for viewport in ("", "-mobile"):
                    asset = ROOT / f"public/images/blog/al-exal-quantile-calibration/{name}-{theme}{viewport}.svg"
                    with self.subTest(asset=asset.name):
                        svg = ET.parse(asset).getroot()
                        self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                        self.assertTrue(svg.get("viewBox"))
                        self.assertNotIn("local_audit_reports", asset.read_text())
                        self.assertNotIn("package-src", asset.read_text())
                        self.assertTrue(all(line == line.rstrip() for line in asset.read_text().splitlines()))

    def test_private_material_and_unverified_claims_stay_out(self):
        for phrase in (
            "local_audit_reports", "WEBSITE_CODEX", "Hetero_exAL.zip",
            "feature/exdqlm-scale-calibration-vnext", "analysis/source", "reg.csv",
            "c493ad0", "419cb7f", "unpublished", "working paper", "1.817",
            "1.816", "posterior-concentration", "above 6.43%", "VERIFIED_",
        ):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase.lower(), self.text.lower())
        for phrase in ("this matters", "cutting-edge", "actionable insights", "unique blend"):
            self.assertNotIn(phrase, self.body.lower())

    def test_repository_checks_do_not_become_public_assets(self):
        config = yaml.safe_load((ROOT / "_config.yml").read_text())
        self.assertIn("tests/", config["exclude"])
        self.assertIn("local_audit_reports/", config["exclude"])

    def test_target_and_calibration_assumptions_are_explicit(self):
        for phrase in (
            "model quantile restriction", "zero shape", "log-scale term",
            "restricted, misspecified regression class", "Posterior means",
            "first sorted residual", "Ties remain ties",
            "proportional to the scale", "not a consequence of knowing the scale",
            "nonconstant affine", "minimizer set", "held-out corrections",
            "not a guarantee", "not proof of a global maximum",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.body)
        self.assertIn(r"\rho_\tau", self.body)
        self.assertIn(r"F(a-\mid x)\leq\tau\leq F(a\mid x)", self.body)
        self.assertIn("-1.64485+0.14206x", self.body)
        self.assertIn("not an estimated exAL result", self.body)

    def test_fresh_and_legacy_experiments_cannot_be_conflated(self):
        for phrase in ("400 independent samples", "500 observations",
                       "estimated affine", "same correction choices",
                       "fresh observations", "whole dataset IDs"):
            self.assertIn(phrase, self.body)
        for retired in ("77/400", "374/400", "377/400", "10.4 times",
                        "scale was known", "4.13%", "8.779", "6.607"):
            self.assertNotIn(retired, self.body)

    def test_total_loss_and_uncertainty_objects_are_distinct(self):
        for phrase in (
            "**Total loss**", "**Excess loss**", "absolute conditional error",
            "not an interval for the next response", "calibrated posterior",
            "full case bootstrap", "scale and shape", "resampling weights",
            "do not estimate pointwise quantile coverage", "independent pairs",
            "not a rolling forecasting system",
        ):
            self.assertIn(phrase, self.body)

    def test_native_disclosures_and_theme_safe_printing_are_preserved(self):
        ids = re.findall(r'<details id="([^"]+)" markdown="1">', self.body)
        self.assertEqual(set(ids), {
            "likelihood-details", "calibration-details", "comparison-details",
            "uncertainty-details", "inference-details",
        })
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(self.body.count("<summary>"), len(ids))
        self.assertEqual(self.body.count("</details>"), len(ids))
        self.assertIn("/public/js/al-exal-quantile-calibration.js", self.body)
        script = (ROOT / "public/js/al-exal-quantile-calibration.js").read_text()
        self.assertIn('"beforeprint"', script)
        self.assertIn('"afterprint"', script)
        self.assertIn('".al-exal-note details"', script)
        self.assertIn('loading="eager"', (ROOT / "_includes/al_exal_figure.html").read_text())

    def test_print_palette_also_resets_header_and_page_surfaces(self):
        css = (ROOT / "public/css/al-exal-quantile-calibration.css").read_text()
        printing = css.split("@media print", 1)[1]
        self.assertIn("html.dark-theme", printing)
        self.assertIn("body.dark-theme", printing)
        self.assertIn("--surface-2: #f1f6f3", printing)
        self.assertIn("background: #ffffff !important", printing)

    def test_tables_are_keyboard_accessible_and_semantic(self):
        self.assertTrue(self.parsed.tables)
        self.assertNotIn(None, self.parsed.by_caption)
        self.assertTrue(all(h.get("scope") in {"col", "row", "colgroup", "rowgroup"}
                            for h in self.parsed.headings))
        ids = set(self.parsed.by_caption)
        regions = {r.get("aria-labelledby") for r in self.parsed.regions if r.get("tabindex") == "0"}
        self.assertTrue(ids.issubset(regions))

    def test_all_matched_control_cells_remain_verified(self):
        expected = {
            "ml-controls-caption": [
                ["AL, constant", "None", "0.10397", "0.830", "1.09"],
                ["AL, constant", "Global", "0.10397", "0.830", "1.09"],
                ["AL, affine", "None", "0.10390", "0.762", "1.04"],
                ["AL, affine", "Global", "0.10390", "0.762", "1.04"],
                ["AL, affine", "Standardized", "0.10390", "0.762", "1.04"],
                ["AL, affine", "Risk-weighted", "0.10390", "0.769", "1.05"],
                ["exAL, constant", "None", "0.11317", "10.031", "3.97"],
                ["exAL, constant", "Global", "0.11182", "8.683", "3.24"],
                ["exAL, affine", "None", "0.10571", "2.575", "2.40"],
                ["exAL, affine", "Global", "0.10406", "0.920", "1.15"],
                ["exAL, affine", "Standardized", "0.10377", "0.629", "0.94"],
                ["exAL, affine", "Risk-weighted", "0.10380", "0.668", "0.98"],
            ],
            "vb-controls-caption": [
                ["AL, constant", "None", "0.10394", "0.800", "1.06"],
                ["AL, constant", "Global", "0.10394", "0.809", "1.06"],
                ["AL, affine", "None", "0.10386", "0.726", "1.01"],
                ["AL, affine", "Global", "0.10387", "0.739", "1.02"],
                ["AL, affine", "Standardized", "0.10388", "0.740", "1.02"],
                ["AL, affine", "Risk-weighted", "0.10389", "0.752", "1.04"],
                ["exAL, constant", "None", "0.10883", "5.699", "3.08"],
                ["exAL, constant", "Global", "0.10668", "3.540", "2.21"],
                ["exAL, affine", "None", "0.10737", "4.237", "3.23"],
                ["exAL, affine", "Global", "0.10431", "1.178", "1.30"],
                ["exAL, affine", "Standardized", "0.10377", "0.638", "0.95"],
                ["exAL, affine", "Risk-weighted", "0.10381", "0.675", "0.98"],
            ],
        }
        for caption, rows in expected.items():
            with self.subTest(caption=caption):
                actual = self.parsed.by_caption[caption][1:]
                self.assertEqual(len(actual), 12)
                self.assertEqual({tuple(row[:2]): row[2:] for row in actual},
                                 {tuple(row[:2]): row[2:] for row in rows})

    def test_fresh_ml_risks_and_the_stronger_gaussian_control(self):
        self.assertEqual(self.parsed.by_caption["primary-risk-caption"][1:], [
            ["QR / constant AL", "0.10397", "0.830", "1.09"],
            ["Varying AL", "0.10390", "0.762", "1.04"],
            ["Raw varying exAL", "0.10571", "2.575", "2.40"],
            ["exAL + global shift", "0.10406", "0.920", "1.15"],
            ["exAL + scaled shift", "0.10377", "0.629", "0.94"],
            ["Gaussian + scale", "0.10354", "0.406", "0.76"],
        ])
        self.assertIn("0.128% of AL's total loss", self.body)
        self.assertIn("17.4% of its excess loss", self.body)
        self.assertIn("0.000091 to 0.000177", self.body)
        self.assertIn("0.000085 to 0.000185", self.body)
        self.assertIn("not the oracle", self.body)

    def test_variational_primary_pair_remains_a_point_estimator_comparison(self):
        self.assertIn("posterior-mean signals", self.body)
        self.assertIn("0.000102", self.body)
        self.assertIn("0.000063 to 0.000142", self.body)
        self.assertIn("0.000058 to 0.000148", self.body)
        self.assertIn("0.098% of total loss", self.body)
        self.assertIn("13.8% of excess loss", self.body)
        self.assertIn("not a claim about exact posterior inference", self.body)
        self.assertIn("3,200 primary variational fits", self.body)
        self.assertIn("did not establish adequate mixing for exAL", self.body)
        self.assertIn("Only 22 fits met all targets", self.body)
        self.assertIn("none of the exAL fits did", self.body)

    def test_repair_failure_and_finite_sample_cost_are_not_hidden(self):
        for phrase in ("200 additional samples", "0.000087", "0.000034 to 0.000140",
                       "variance stayed the same", "jump", "4.51 percentage points",
                       "fitted affine scale could not represent"):
            self.assertIn(phrase, self.body)

    def test_interior_hit_claims_use_new_estimated_scale_runs(self):
        self.assertIn("1.11% and 8.74%", self.body)
        self.assertIn("5.07% and 5.05%", self.body)
        self.assertIn("not a promise about every fitted sample", self.body)

    def test_unsettled_bootstrap_endpoints_cannot_become_coverage_claims(self):
        for phrase in ("399 case resamples", "999 draws", "without failed fits",
                       "two of the five", "0.05 local response", "0.070",
                       "withholding a comparative coverage claim", "not proof"):
            self.assertIn(phrase, self.body)
        self.assertNotIn("pointwise-coverage-caption", self.parsed.by_caption)
        for unsupported in ("98/100", "97/100", "96/100", "35/100", "20/100", "31/100"):
            self.assertNotIn(unsupported, self.body)

    def test_absolute_value_math_cannot_turn_into_a_markdown_table(self):
        self.assertNotRegex(self.body, r"\$\$\s*\|")
        self.assertEqual(self.body.count("$$") % 2, 0)


if __name__ == "__main__":
    unittest.main()
