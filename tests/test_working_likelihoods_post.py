"""Publication guards for the standalone working-likelihoods essay."""
from datetime import date
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
POST = ROOT / '_posts/2026-12-14-some-thoughts-on-building-better-working-likelihoods.md'
TITLE = 'Some Thoughts on Building Better Working Likelihoods'
ROUTE = '/2026/12/14/some-thoughts-on-building-better-working-likelihoods/'


class WorkingLikelihoodsPostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = POST.read_text()
        _, front, cls.content = cls.source.split('---', 2)
        cls.metadata = yaml.safe_load(front)

    def test_standalone_identity_and_honest_publication_date(self):
        self.assertEqual(self.metadata['title'], TITLE)
        self.assertEqual(self.metadata['permalink'], ROUTE)
        self.assertEqual(self.metadata['date'], date(2026, 12, 14))
        self.assertEqual(self.metadata['updated'], self.metadata['date'])
        self.assertEqual(self.metadata['author'], 'Antonio de León')
        self.assertTrue(self.metadata['published'])
        self.assertTrue(self.metadata['math'])
        self.assertEqual(self.metadata['layout'], 'post')
        self.assertNotRegex(self.content, r'(?m)^# ')
        self.assertTrue((ROOT / '_posts/2026-12-13-al-exal-quantile-calibration.md').is_file())
        matches = [p for p in (ROOT / '_posts').glob('*.md') if f'title: "{TITLE}"' in p.read_text()]
        self.assertEqual(matches, [POST])

    def test_only_used_references_are_listed(self):
        body, bibliography = self.content.split('## References', 1)
        body_urls = re.findall(r'\((https://[^\s)]+)\)', body)
        reference_urls = re.findall(r'\((https://[^\s)]+)\)', bibliography)
        self.assertEqual(set(body_urls), set(reference_urls))
        self.assertEqual(len(reference_urls), 11)
        self.assertEqual(len(set(reference_urls)), 11)
        self.assertIn('Yan, Y., Zheng, X., and Kottas, A.', bibliography)
        self.assertIn('https://doi.org/10.1214/25-BA1507', bibliography)

    def test_no_instructions_or_replacement_study_were_published(self):
        for phrase in ('BEGIN ARTICLE', 'END ARTICLE', 'EDITORIAL NOTES', 'CODEX IMPLEMENTATION',
                       'local_audit_reports', '/data/', '/home/', 'exdqlm', '400 samples'):
            self.assertNotIn(phrase, self.source)
        body = self.content.split('## References', 1)[0].rstrip()
        self.assertTrue(body.endswith('In the intercept-only example, it was “nothing.”'))

    def test_native_math_and_qualified_targets_remain(self):
        self.assertEqual(self.content.count('$$') % 2, 0)
        self.assertNotRegex(self.content, r'(?<!\$)\$(?!\$)')
        for expression in (r'a^*(G)', r'G(\mu^*)', r'\widehat Q_\tau(Y-\widehat\mu)',
                           r'm(x)-q_\tau(x)=s(x)d', r'\widehat s(x)\widehat c'):
            self.assertIn(expression, self.content)
        for qualification in ('joint optimum', 'constant scale', 'weighted quantile',
                              'future price', 'sampling variability'):
            self.assertIn(qualification, self.content)


if __name__ == '__main__':
    unittest.main()
