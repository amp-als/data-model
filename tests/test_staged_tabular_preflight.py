"""Offline regressions for the opt-in staged-tabular preflight profile."""

import argparse
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from synapse_dataset_manager import cli
from synapse_dataset_manager.updates import staged_tabular_preflight as preflight


class StagedTabularPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.phi = self.root / 'phi.yaml'
        self.phi.write_text('version: 1\nforbidden_columns: [mrn]\n')
        self.dates = self.root / 'dates.yaml'
        self.dates.write_text('version: 1\nallowed_columns:\n  all_files: [collection_date]\n  by_view: {}\n  by_view_prefix: {}\n')
        self.settings = {
            'phi_pii_columns_file': str(self.phi),
            'date_screening_policy_file': str(self.dates),
            'preflight_report': str(self.root / 'report.md'),
        }

    def test_universal_gate_is_view_independent_and_value_free(self):
        path = self.root / 'staged.csv'
        path.write_text('subject,notes,collection_date\na,"seen 2021-03-04",2021-03-04\n')
        with self.assertRaisesRegex(ValueError, 'disallowed date values: notes: 1 cells'):
            preflight.validate({'id': path}, self.settings)
        report = Path(self.settings['preflight_report']).read_text()
        self.assertIn('# Staged Tabular Preflight Report', report)
        self.assertNotIn('seen 2021-03-04', report)

    def test_tab_delimited_txt_headers_are_scanned(self):
        path = self.root / 'staged.txt'
        path.write_text('subject\tmrn\nparticipant-1\t123\n')
        with self.assertRaisesRegex(ValueError, 'forbidden PHI/PII headers: mrn'):
            preflight.validate({'id': path}, self.settings)

    def test_binary_xls_is_not_a_generic_tabular_input(self):
        path = self.root / 'legacy.xls'
        path.write_bytes(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1')
        self.assertFalse(preflight.is_tabular(path))
        with self.assertRaisesRegex(ValueError, 'Unsupported staged-tabular preflight file type'):
            preflight.read_headers(path)

    def test_discovery_never_assigns_and_approved_manifest_enables_strict_checks(self):
        staged = self.root / 'participants.csv'
        staged.write_text('id,sex\n1,F\n')
        dictionary = self.root / 'dictionary.csv'
        dictionary.write_text('View Name,Field\nParticipants,id\n,sex\nVisits,id\n,visit\n')
        manifest = self.root / 'manifest.json'
        preflight.write_discovery_manifest({'id': staged}, dictionary, manifest)
        draft = manifest.read_text()
        self.assertIn('"view": null', draft)
        self.assertIn('Participants', draft)
        with self.assertRaisesRegex(ValueError, 'status'):
            preflight.validate_approved_manifest({'id': staged}, dictionary, manifest)
        manifest.write_text('''{
  "version": 1,
  "status": "approved",
  "mappings": [{"source_id": "id", "source_filename": "participants.csv", "view": "Visits"}]
}\n''')
        with self.assertRaisesRegex(ValueError, 'file headers absent from dictionary: sex'):
            preflight.validate_approved_manifest({'id': staged}, dictionary, manifest)
        manifest.write_text('''{
  "version": 1,
  "status": "approved",
  "mappings": [{"source_id": "id", "source_filename": "participants.csv", "view": "Participants"}]
}\n''')
        preflight.validate_approved_manifest({'id': staged}, dictionary, manifest)

    def test_create_fails_before_mapping_or_template_artifacts(self):
        staged = self.root / 'staged.csv'
        staged.write_text('mrn,notes\n1,2021-03-04\n')
        annotations = self.root / 'annotations'
        annotations.mkdir()
        config = SimpleNamespace(
            BASE_DIR=str(self.root), SCHEMA_BASE_PATH='unused', VERBOSE=False,
            ANNOTATIONS_DIR=str(annotations), AI_ENABLED=False,
            full_config={'preflight_profiles': {'safe': {
                'phi_pii_columns_file': str(self.phi),
                'date_screening_policy_file': str(self.dates),
            }}},
        )
        config.get_dataset_config = lambda _name: {'preflight_profile': 'safe'}
        args = argparse.Namespace(
            link_dataset=False, use_config=None, staging_folder='synStage',
            dataset_name='Example', dataset_type=None, preflight_profile=None,
            preflight_report=None, preflight_data_dict=None,
            preflight_discovery_manifest=None, mapping='mapping/should_not_exist.dict',
            generate_mapping=None, metadata=None, mapping_source='auto',
            skip_mapping_generation=False, mapping_max_values=50, skip_ai=True,
            infer_variant_types=False, force_infer_variant_types=False,
        )
        with patch.object(cli, 'get_all_schemas', return_value={}), \
             patch.object(cli, 'connect_to_synapse', return_value=Mock()), \
             patch.object(cli, 'enumerate_files_with_folders', return_value={
                 'synFile': {'name': 'staged.csv', 'annotations': {}}
             }), \
             patch.object(cli, 'download_file_for_analysis', return_value=str(staged)), \
             patch.object(cli, 'create_annotation_template') as templates:
            with self.assertRaisesRegex(ValueError, 'Staged-tabular preflight failed'):
                cli.handle_create_workflow(args, config)
        templates.assert_not_called()
        self.assertEqual(list(annotations.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
