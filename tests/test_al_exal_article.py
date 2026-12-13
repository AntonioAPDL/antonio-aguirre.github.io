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

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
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
            self.table = None


class ALExALArticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = POST.read_text()
        _, metadata, cls.body = cls.text.split("---", 2)
        cls.metadata = yaml.safe_load(metadata)

    def test_publication_metadata(self):
        self.assertIs(self.metadata["published"], True)
        self.assertEqual(self.metadata["date"], date(2026, 12, 13))
        self.assertEqual(self.metadata["permalink"], "/2026/12/13/al-exal-quantile-calibration/")
        self.assertFalse(self.metadata.get("noindex", False))
        self.assertIsNot(self.metadata.get("sitemap"), False)
        self.assertFalse((ROOT / "_drafts/al-exal-quantile-calibration.md").exists())

    def test_all_five_references_are_used_in_the_body(self):
        body, references = self.body.split("## References", 1)
        entries = [line for line in references.splitlines() if line.startswith("- ")]
        self.assertEqual(len(entries), 5)
        for entry in entries:
            url = re.search(r"\((https://doi\.org/.+)\)\.$", entry).group(1)
            with self.subTest(url=url):
                self.assertIn(url, body)

    def test_all_figure_variants_are_valid_local_assets(self):
        figures = re.findall(r'include al_exal_figure.html name="([^"]+)"', self.body)
        self.assertEqual(figures, ["same-average", "latent-sign", "check-loss", "calibration-repair", "intervals"])
        for name in figures:
            for theme in ["light", "dark"]:
                for viewport in ["", "-mobile"]:
                    asset = ROOT / f"public/images/blog/al-exal-quantile-calibration/{name}-{theme}{viewport}.svg"
                    with self.subTest(asset=asset.name):
                        self.assertEqual(ET.parse(asset).getroot().tag, "{http://www.w3.org/2000/svg}svg")

    def test_calibration_table_retains_the_verified_results(self):
        parsed = Tables()
        parsed.feed(self.body)
        self.assertEqual(len(parsed.tables), 4)
        self.assertEqual(parsed.tables[2][1:], [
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
                       "not a property of the correction", "not a claim that heteroskedasticity always"]:
            self.assertIn(phrase, self.body)
        for phrase in ["local_audit_reports", "WEBSITE_CODEX", "analysis/source", "reg.csv"]:
            self.assertNotIn(phrase, self.body)


if __name__ == "__main__":
    unittest.main()
