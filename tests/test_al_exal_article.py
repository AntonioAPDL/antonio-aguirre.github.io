"""Keep the published simulation note, references, and display assets consistent."""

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

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "caption":
            self.caption_id = dict(attrs).get("id")
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in {"th", "td"} and self.row is not None:
            self.cell = []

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

    def test_publication_metadata(self):
        self.assertIs(self.metadata["published"], True)
        self.assertEqual(self.metadata["date"], date(2026, 12, 13))
        self.assertEqual(self.metadata["permalink"], "/2026/12/13/al-exal-quantile-calibration/")
        self.assertFalse(self.metadata.get("noindex", False))
        self.assertIsNot(self.metadata.get("sitemap"), False)
        self.assertFalse((ROOT / "_drafts/al-exal-quantile-calibration.md").exists())

    def test_all_seven_expected_references_are_used_in_the_body(self):
        body, references = self.body.split("## References", 1)
        entries = [line for line in references.splitlines() if line.startswith("- ")]
        expected = {
            "https://doi.org/10.2307/1913643",
            "https://doi.org/10.1016/S0167-7152(01)00124-9",
            "https://doi.org/10.1214/25-BA1507",
            "https://doi.org/10.1111/insr.12114",
            "https://doi.org/10.1214/aos/1176345338",
            "https://doi.org/10.21136/AM.2020.0295-19",
            "https://doi.org/10.1093/biomet/asz006",
        }
        self.assertEqual(len(entries), len(expected))
        actual = set()
        for entry in entries:
            url = re.search(r"\((https://doi\.org/.+)\)\.$", entry).group(1)
            actual.add(url)
            with self.subTest(url=url):
                self.assertIn(url, body)
        self.assertEqual(actual, expected)

    def test_all_figure_variants_are_valid_local_assets(self):
        figures = re.findall(r'include al_exal_figure.html name="([^"]+)"', self.body)
        self.assertEqual(len(figures), 5)
        self.assertEqual(set(figures), {"same-average", "latent-sign", "check-loss", "calibration-repair", "intervals"})
        self.assertEqual(figures[0], "same-average")
        for name in figures:
            for theme in ["light", "dark"]:
                for viewport in ["", "-mobile"]:
                    asset = ROOT / f"public/images/blog/al-exal-quantile-calibration/{name}-{theme}{viewport}.svg"
                    with self.subTest(asset=asset.name):
                        self.assertEqual(ET.parse(asset).getroot().tag, "{http://www.w3.org/2000/svg}svg")

    def test_calibration_table_retains_the_verified_results(self):
        self.assertEqual(self.parsed.by_caption["scale-calibration-caption"][1:], [
            ["True quantile (oracle)", "5.00%", "0.000", "0.00"],
            ["Raw exAL", "6.84%", "10.205", "4.01"],
            ["Global correction", "5.09%", "8.779", "3.27"],
            ["Proportional", "5.10%", "6.607", "2.93"],
            ["Weighted proportional", "4.13%", "5.879", "2.55"],
            ["Two-parameter / direct QR", "5.22%", "0.841", "1.07"],
        ])

    def test_private_research_and_unsupported_bound_are_not_published(self):
        for phrase in ["unpublished", "working paper", "research status", "revision 2",
                       "posterior-concentration", "Q-DESN", "1.817", "1.816", "above 6.43%"]:
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase.lower(), self.body.lower())

    def test_scientific_limits_and_private_asset_boundary_remain_clear(self):
        for phrase in ["scale was known", "unique solution", "training observations",
                       "not a property of the correction", "not a claim that heteroskedasticity always",
                       "one-step approximation", "not a full exAL refit",
                       "no automatic coverage guarantee", "sandwich-adjusted Bayesian AL",
                       "unpenalized check-loss objective", "not a corrected exAL posterior",
                       "posterior predictive", "time structure"]:
            self.assertIn(phrase, self.body)
        for phrase in ["local_audit_reports", "WEBSITE_CODEX", "analysis/source", "reg.csv"]:
            self.assertNotIn(phrase, self.body)

    def test_matched_point_estimators_retain_the_verified_results(self):
        self.assertEqual(self.parsed.by_caption["matched-caption"][1:], [
            ["Laplace", "1.762", "1.615", "1.095"],
            ["Normal", "0.890", "0.838", "0.581"],
            ["Student (5 df)", "1.121", "1.012", "0.628"],
            ["True exAL", "0.729", "0.674", "0.586"],
            ["Perturbed exAL", "0.835", "0.778", "0.664"],
            ["Normal, varying scale", "0.841", "0.773", "8.779"],
        ])

    def test_two_stage_uncertainty_diagnostic_retains_counts_and_widths(self):
        self.assertEqual(self.parsed.by_caption["propagation-caption"][1:], [
            ["Vary slope; equal residual weights", "19.25% 77/400", "0.112"],
            ["Fixed slope; bootstrap residual weights", "93.50% 374/400", "0.742"],
            ["Propagate both stages", "94.25% 377/400", "0.754"],
        ])
        self.assertIn("399 slope draws per sample identical", self.body)
        self.assertIn("Every residual still got equal weight", self.body)
        self.assertIn("fixed-slope control", self.body)

    def test_pointwise_intervals_remain_separate_from_future_hits(self):
        self.assertEqual(self.parsed.by_caption["laplace-pointwise-caption"][1:], [
            ["Bayesian AL posterior", "60.00%", "58.00%", "59.75%"],
            ["Direct QR bootstrap", "96.25%", "96.50%", "93.75%"],
            ["Recentered exAL bootstrap", "95.00%", "94.25%", "94.75%"],
        ])
        self.assertEqual(self.parsed.by_caption["scale-pointwise-caption"][1:], [
            ["Bayesian AL posterior", "83.25%", "63.00%", "61.25%"],
            ["Direct QR bootstrap", "95.25%", "95.50%", "94.50%"],
            ["Recentered exAL bootstrap", "0.00%", "96.25%", "19.25%"],
        ])
        self.assertIn("not prediction intervals for future responses", self.body)

    def test_optional_material_is_native_scoped_and_printable(self):
        disclosures = re.findall(r'<details id="([^"]+)" markdown="1">', self.body)
        self.assertEqual(len(disclosures), 6)
        self.assertEqual(len(set(disclosures)), 6)
        self.assertEqual(self.body.count("<summary>"), len(disclosures))
        self.assertEqual(self.body.count("</details>"), len(disclosures))
        self.assertIn("/public/js/al-exal-quantile-calibration.js", self.body)
        script = (ROOT / "public/js/al-exal-quantile-calibration.js").read_text()
        self.assertIn('"beforeprint"', script)
        self.assertIn('"afterprint"', script)
        self.assertIn('".al-exal-note details"', script)
        include = (ROOT / "_includes/al_exal_figure.html").read_text()
        self.assertIn('loading="eager"', include)

    def test_absolute_value_notation_cannot_become_a_markdown_table(self):
        self.assertIn(r"\lvert h\rvert", self.body)
        self.assertNotIn("$$|h|", self.body)


if __name__ == "__main__":
    unittest.main()
