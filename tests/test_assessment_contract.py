"""Contract tests for per-document assessment fields."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from templates.common.python.assessment_forms import KIND_FIELDS, KINDS, preflight, validate_data  # noqa: E402
from templates.common.python.content import ContentDataError  # noqa: E402


WRONG_METADATA = {
    'advisor-review': ('reviewer', '王示例'),
    'reviewer-review': ('advisor', '李示例'),
    'defense-record': ('reviewer', '王示例'),
    'grade-assessment': ('advisor', '李示例'),
}


class AssessmentContractTest(unittest.TestCase):
    def fixture(self, kind):
        path = ROOT / 'templates' / kind / 'fixtures' / 'normal.json'
        return json.loads(path.read_text(encoding='utf-8'))

    def test_normal_fixtures_validate(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                validate_data(self.fixture(kind), kind)

    def test_schema_fields_match_kind_allowlist(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                schema = json.loads(
                    (ROOT / 'templates' / kind / 'schema' / f'{kind}.schema.json').read_text(encoding='utf-8')
                )
                metadata = set(schema['properties']['metadata']['properties'])
                sections = set(schema['properties']['sections']['properties'])
                expected_sections = set(KIND_FIELDS[kind]['sections'])
                self.assertEqual(metadata, set(KIND_FIELDS[kind]['metadata']))
                if kind == 'defense-record':
                    self.assertNotIn('editable_headings', sections)
                    self.assertEqual(sections, expected_sections | {'writing_guidance'})
                else:
                    self.assertIn('editable_headings', sections)
                    self.assertEqual(
                        sections,
                        expected_sections | {'editable_headings', 'writing_guidance'},
                    )
                guidance = set(
                    schema['properties']['sections']['properties']['writing_guidance']['properties']
                )
                self.assertEqual(guidance, set(KIND_FIELDS[kind]['guidance']))

    def test_layout_covers_kind_fields(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                layout = json.loads(
                    (ROOT / 'templates' / kind / 'spec' / 'layout.json').read_text(encoding='utf-8')
                )
                regions = layout.get('regions', [])
                metadata_sources = {r.get('value') for r in regions if r.get('source') == 'metadata'}
                self.assertEqual(set(KIND_FIELDS[kind]['metadata']), metadata_sources)
                section_refs = {
                    ref
                    for r in regions
                    for ref in (r.get('source'), r.get('value'), r.get('key'))
                    if ref
                }
                self.assertNotIn('editable_headings', section_refs)
                if kind == 'defense-record':
                    self.assertNotIn('editable-intro', {r.get('key') for r in regions})
                for field in KIND_FIELDS[kind]['sections']:
                    self.assertIn(field, section_refs)
                guidance_keys = {
                    r['guidance_style']['key']
                    for r in regions
                    if isinstance(r.get('guidance_style'), dict) and 'key' in r['guidance_style']
                }
                self.assertEqual(set(KIND_FIELDS[kind]['guidance']), guidance_keys)

    def test_defense_unrendered_fields_are_rejected(self):
        data = self.fixture('defense-record')
        data['metadata']['college'] = '测试学院'
        with self.assertRaises(ContentDataError) as raised:
            validate_data(data, 'defense-record')
        self.assertIn('college', str(raised.exception))

        data = self.fixture('defense-record')
        data['sections']['comments'] = []
        with self.assertRaises(ContentDataError) as raised:
            validate_data(data, 'defense-record')
        self.assertIn('comments', str(raised.exception))

        data = self.fixture('defense-record')
        data['sections']['writing_guidance'] = {'comments': []}
        with self.assertRaises(ContentDataError) as raised:
            validate_data(data, 'defense-record')
        self.assertIn('comments', str(raised.exception))

        data = self.fixture('defense-record')
        data.setdefault('sections', {})['editable_headings'] = True
        with self.assertRaises(ContentDataError) as raised:
            validate_data(data, 'defense-record')
        self.assertIn('editable_headings', str(raised.exception))

    def test_defense_fixtures_preflight(self):
        fixtures = sorted((ROOT / 'templates' / 'defense-record' / 'fixtures').glob('*.json'))
        self.assertEqual(len(fixtures), 18)
        normal = validate_data(json.loads((ROOT / 'templates' / 'defense-record' / 'fixtures' / 'normal.json').read_text(encoding='utf-8')), 'defense-record')
        try:
            preflight(normal, 'defense-record')
        except FileNotFoundError as error:
            self.skipTest(f'official fonts unavailable: {error}')
        expected_overflow = {'overflow.json', 'overflow-body.json'}
        raised_overflow = set()
        for path in fixtures:
            with self.subTest(fixture=path.name):
                data = validate_data(json.loads(path.read_text(encoding='utf-8')), 'defense-record')
                try:
                    preflight(data, 'defense-record')
                except ContentDataError as error:
                    if path.name not in expected_overflow or 'SINGLE_PAGE_OVERFLOW' not in str(error):
                        raise
                    raised_overflow.add(path.name)
        self.assertEqual(raised_overflow, expected_overflow)

    def test_wrong_form_metadata_is_rejected(self):
        for kind, (field, value) in WRONG_METADATA.items():
            with self.subTest(kind=kind):
                data = self.fixture(kind)
                data['metadata'][field] = value
                with self.assertRaises(ContentDataError) as raised:
                    validate_data(data, kind)
                self.assertIn(f'not used by {kind}', str(raised.exception))

    def test_wrong_form_sections_are_rejected(self):
        cases = {
            'advisor-review': ('questions', []),
            'reviewer-review': ('members', []),
            'defense-record': ('suggested_grade', ''),
            'grade-assessment': ('questions', []),
        }
        for kind, (field, value) in cases.items():
            with self.subTest(kind=kind):
                data = self.fixture(kind)
                data['sections'][field] = value
                with self.assertRaises(ContentDataError) as raised:
                    validate_data(data, kind)
                self.assertIn(f'not used by {kind}', str(raised.exception))

    def test_foreign_guidance_key_is_rejected(self):
        data = self.fixture('advisor-review')
        data['sections']['writing_guidance'] = {'comments': [], 'questions': []}
        with self.assertRaises(ContentDataError) as raised:
            validate_data(data, 'advisor-review')
        self.assertIn('writing_guidance', str(raised.exception))
        self.assertIn('questions', str(raised.exception))
        self.assertIn('accepts only', str(raised.exception))


if __name__ == '__main__':
    unittest.main()
