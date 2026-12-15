"""Scientific and presentation guards independent of editorial phrasing."""
from datetime import date
from html.parser import HTMLParser
import json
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
        self.by_caption, self.by_key, self.regions, self.headings = {}, {}, [], []
        self.table = self.row = self.cell = None
        self.caption_id = self.row_key = None
        self.keyed = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("role") == "region":
            self.regions.append(attrs)
        if tag == "table":
            self.table, self.keyed = [], {}
        elif tag == "caption":
            self.caption_id = attrs.get("id")
        elif tag == "tr" and self.table is not None:
            self.row, self.row_key = [], attrs.get("data-procedure")
        elif tag in {"th", "td"} and self.row is not None:
            self.cell = []
            if tag == "th":
                self.headings.append(attrs)
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_data(self, value):
        if self.cell is not None:
            self.cell.append(value)

    def handle_endtag(self, tag):
        if tag in {"th", "td"} and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            if self.row_key:
                if self.row_key in self.keyed:
                    raise ValueError("Duplicate procedure key")
                self.keyed[self.row_key] = self.row
            self.row = None
        elif tag == "table" and self.table is not None:
            self.by_caption[self.caption_id] = self.table
            self.by_key[self.caption_id] = self.keyed
            self.table = self.caption_id = None


class ALExALArticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = POST.read_text()
        _, front, cls.body = cls.text.split("---", 2)
        cls.metadata = yaml.safe_load(front)
        cls.parsed = Tables()
        cls.parsed.feed(cls.body)

    def test_identity_and_revision_metadata(self):
        self.assertIs(self.metadata["published"], True)
        for word in ("AL", "exAL", "regression"):
            self.assertIn(word, self.metadata["title"])
        self.assertEqual(self.metadata["date"], date(2026, 12, 13))
        self.assertGreaterEqual(self.metadata["updated"], self.metadata["date"])
        self.assertEqual(self.metadata["last_modified_at"], self.metadata["updated"])
        self.assertEqual(self.metadata["permalink"], "/2026/12/13/al-exal-quantile-calibration/")
        self.assertFalse(self.metadata.get("noindex", False))
        self.assertEqual(len(list((ROOT / "_posts").glob("*al-exal-quantile-calibration*"))), 1)

    def test_each_retained_reference_has_a_body_citation(self):
        body, bibliography = self.body.split("## References", 1)
        urls = re.findall(r"\((https://doi\.org/\S+)\)\.", bibliography)
        self.assertEqual(len(urls), len(set(urls)))
        self.assertTrue({"https://doi.org/10.2307/1913643",
                         "https://doi.org/10.1016/S0167-7152(01)00124-9",
                         "https://doi.org/10.1214/25-BA1507"} <= set(urls))
        for url in urls:
            self.assertIn(url, body)

    def test_declared_figures_have_themed_responsive_accessible_assets(self):
        includes = re.findall(r'include al_exal_figure\.html name="([^"]+)" width="(\d+)" height="(\d+)" mobile_height="(\d+)"', self.body)
        self.assertTrue(includes)
        self.assertEqual(len(includes), len({r[0] for r in includes}))
        for name, width, height, mobile_height in includes:
            for theme in ("light", "dark"):
                for suffix, dimensions in (("", (width, height)), ("-mobile", ("420", mobile_height))):
                    path = ROOT / f"public/images/blog/al-exal-quantile-calibration/{name}-{theme}{suffix}.svg"
                    with self.subTest(path=path):
                        svg = ET.parse(path).getroot()
                        self.assertEqual((svg.get("width"), svg.get("height")), dimensions)
                        self.assertEqual(svg.get("role"), "img")
                        self.assertTrue(svg.find("{http://www.w3.org/2000/svg}desc").text)
                        self.assertTrue(all(line == line.rstrip() for line in path.read_text().splitlines()))
        actual = {p.name for p in (ROOT / "public/images/blog/al-exal-quantile-calibration").glob("*.svg")}
        expected = {f"{n}-{t}{s}.svg" for n, *_ in includes for t in ("light", "dark") for s in ("", "-mobile")}
        self.assertTrue(expected <= actual)

    def test_existing_section_and_full_size_image_links_remain_valid(self):
        for name in ('where-the-warnings-occur', 'a-shift-can-also-change-the-slope',
                     'why-a-quantile-model-can-miss', 'correct-the-residuals-not-just-the-average',
                     'give-al-the-same-opportunity', 'when-the-correction-is-the-wrong-move',
                     'uncertainty-has-to-include-the-adjustment', 'what-i-would-keep'):
            self.assertIn(f'id="{name}"', self.body)
        directory = ROOT / 'public/images/blog/al-exal-quantile-calibration'
        for family in ('warning-curves', 'line-geometry', 'paired-gains', 'repair-limits'):
            for theme in ('light', 'dark'):
                for suffix in ('', '-mobile'):
                    self.assertTrue((directory / f'{family}-{theme}{suffix}.svg').is_file())
        for name in ('warning-curves', 'line-geometry', 'paired-gains', 'repair-limits'):
            self.assertNotIn(f'include al_exal_figure.html name="{name}"', self.body)

    def test_plain_editorial_style_and_no_unfinished_material(self):
        for phrase in ("this matters", "cutting-edge", "actionable insights", "unique blend",
                       "one warning in twenty", "bill I would", "95 cents", "same opportunity"):
            self.assertNotIn(phrase, self.body)
        self.assertNotRegex(self.body, r"<!--\s*(?:COVERAGE_|MATCHED_|TODO|FIXME)")
        headings = re.findall(r"^## (.+)$", self.body, re.M)
        self.assertIn("Pointwise bootstrap coverage", headings)
        self.assertIn("What the Gaussian comparison establishes", headings)

    def test_private_material_and_retired_unverified_claims_are_absent(self):
        for phrase in ("local_audit_reports", "WEBSITE_CODEX", "Hetero_exAL.zip",
                       "feature/exdqlm-scale-calibration", "/data/muscat_data",
                       "posterior-concentration", "above 6.43%", "77/400", "374/400",
                       "377/400", "8.779", "6.607"):
            self.assertNotIn(phrase.lower(), self.text.lower())
        config = yaml.safe_load((ROOT / "_config.yml").read_text())
        self.assertIn("tests/", config["exclude"])
        self.assertIn("local_audit_reports/", config["exclude"])

    def test_all_matched_control_cells_remain_verified(self):
        expected = json.loads((ROOT / ".github/notes/al_exal_control_values.json").read_text())
        for caption, rows in expected.items():
            actual = self.parsed.by_caption[caption][1:]
            self.assertEqual({tuple(r[:2]): r[2:] for r in actual},
                             {tuple(r[:2]): r[2:] for r in rows})

    def test_primary_risks_are_bound_to_procedures_not_table_positions(self):
        expected = {
            "QR": ["0.10397", "0.830", "1.09"],
            "AL": ["0.10390", "0.762", "1.04"],
            "exAL_raw": ["0.10571", "2.575", "2.40"],
            "exAL_global": ["0.10406", "0.920", "1.15"],
            "exAL_standardized": ["0.10377", "0.629", "0.94"],
            "Gaussian": ["0.10354", "0.406", "0.76"],
        }
        actual = self.parsed.by_key["primary-risk-caption"]
        self.assertEqual({k: r[1:] for k, r in actual.items()}, expected)

    def test_paired_gains_and_denominators_remain_explicit(self):
        for value in ("0.000133", "0.128%", "17.4%", "0.000085 to 0.000185",
                      "0.000091 to 0.000177", "97.5%", "0.000102", "0.098%",
                      "13.8%", "0.000058 to 0.000148", "0.000063 to 0.000142"):
            self.assertIn(value, self.body)
        for value in ("**Total loss**", "**Excess loss**", "percentage points"):
            self.assertIn(value, self.body)

    def test_target_and_estimator_definitions_remain_mathematical(self):
        for expression in (r"\rho_\tau", r"F(a-\mid x)\leq\tau\leq F(a\mid x)",
                           "-1.64485+0.14206x", r"\widehat Q_{.05}(e/\widehat r)",
                           r"\widehat\beta_1+b\widehat k"):
            self.assertIn(expression, self.body)
        self.assertLess(self.body.index("## Two residual corrections"),
                        self.body.index("include al_exal_figure"))

    def test_stress_examples_and_stronger_comparator_remain_visible(self):
        for value in ("0.000087", "0.000034 to 0.000140", "4.51 percentage points",
                      "variance stayed the same", "1.377", "1.536", "Gaussian location-scale"):
            self.assertIn(value, self.body)
        self.assertIn("not the oracle", self.body)

    def test_variational_result_is_not_promoted_to_exact_posterior_validation(self):
        optional = self.body.split('<details id="inference-details"', 1)[1].split("</details>", 1)[0]
        for value in ("posterior-mean", "point procedure", "Only 22 of 48", "none of the exAL",
                      "1.01", "400", "1.13", "3,200", "1,536"):
            self.assertIn(value, optional)
        self.assertIn("unresolved posterior calculation", optional)

    def test_one_example_and_repeated_sample_probabilities_remain_distinct(self):
        for value in ("one sample chosen before scoring", "neither corrected curve is exact",
                      "1.11% and 8.74%", "5.07% and 5.05%", "400 independent samples",
                      "500 observations", "0.94 percentage points"):
            self.assertIn(value, self.body)

    def test_native_disclosures_and_print_behavior_are_preserved(self):
        ids = re.findall(r'<details id="([^"]+)" markdown="1">', self.body)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {"likelihood-details", "calibration-details",
                                   "comparison-details", "uncertainty-details", "inference-details"})
        self.assertEqual(self.body.count("<summary>"), len(ids))
        self.assertEqual(self.body.count("</details>"), len(ids))
        script = (ROOT / "public/js/al-exal-quantile-calibration.js").read_text()
        for value in ('"beforeprint"', '"afterprint"', '".al-exal-note details"'):
            self.assertIn(value, script)
        css = (ROOT / "public/css/al-exal-quantile-calibration.css").read_text()
        self.assertIn("--surface-2: #f1f6f3", css)
        self.assertIn("background: #ffffff !important", css)

    def test_tables_remain_semantic_and_keyboard_accessible(self):
        self.assertTrue(self.parsed.by_caption)
        self.assertNotIn(None, self.parsed.by_caption)
        self.assertTrue(all(h.get("scope") in {"row", "col", "colgroup", "rowgroup"}
                            for h in self.parsed.headings))
        regions = {r.get("aria-labelledby") for r in self.parsed.regions if r.get("tabindex") == "0"}
        self.assertTrue(set(self.parsed.by_caption) <= regions)

    def test_main_and_methods_reading_times_are_opt_in(self):
        for key in ("reading_time_main", "reading_time_methods"):
            self.assertIsInstance(self.metadata[key], int)
            self.assertGreater(self.metadata[key], 0)
        template = (ROOT / "_layouts/post.html").read_text()
        self.assertIn("if page.reading_time_main", template)
        self.assertIn("{{ minutes }} min read", template)
        self.assertIn("page.compact_header != true", template)
        self.assertEqual((ROOT / "blog.html").read_text().count("post.reading_time_main | default: minutes"), 2)

    def test_coverage_is_audited_and_not_mistaken_for_predictive_or_posterior_coverage(self):
        fixture = json.loads((ROOT / ".github/notes/al_exal_coverage_values.json").read_text())
        self.assertTrue(fixture["independent_audit_passed"])
        self.assertEqual(fixture["datasets"], 100)
        self.assertEqual(fixture["bootstrap_draws"], 1999)
        self.assertEqual(fixture["stability_draws"], 4999)
        for caption, expected in fixture["tables"].items():
            self.assertEqual({key: row[1:] for key, row in self.parsed.by_key[caption].items()}, expected)
        for value in ("1,999", "4,999", "2.2 percentage points", "399", "999",
                      "confidence interval", "true percentile", "pointwise", "ML point procedure"):
            self.assertIn(value, self.body)
        self.assertIn(fixture["status_phrase"], self.body)
        self.assertNotIn("coverage guarantee", self.body.lower())

    def test_math_delimiters_cannot_become_markdown_tables(self):
        self.assertNotRegex(self.body, r"\$\$\s*\|")
        self.assertEqual(self.body.count("$$") % 2, 0)


if __name__ == "__main__":
    unittest.main()
