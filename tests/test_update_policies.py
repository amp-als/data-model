"""Offline identity, dictionary, and update integration regressions."""

import argparse
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from synapse_dataset_manager import cli
from synapse_dataset_manager.updates.workflows import biosend_all_als, get_workflow, general
from synapse_dataset_manager.updates.dictionaries import build_mapping, apply_group_annotations


def files(**entries):
    return {sid: {name: {}} for sid, name in entries.items()}


class IdentityTests(unittest.TestCase):
    def test_defaults_never_download(self):
        services = Mock()
        staging = files(syn1='a.csv')
        self.assertEqual(general.prepare(None, staging, '.', {}, services),
                         ({'syn1': 'a.csv'}, {}, {}, {}))
        services.download_file_for_analysis.assert_not_called()

    def test_exact_only_and_no_view_fallback(self):
        existing = {'old': {'Subject-Data.csv': {'viewName': 'subject_data'}}}
        staging = files(new='subject_data.csv')
        self.assertEqual(general.match(existing, staging, {'new': 'subject_data.csv'},
                                       {'new': 'subject_data'}, {}, Mock()), {})

    def test_ambiguous_targets_rejected(self):
        for existing, names in [
            (files(a='x.csv', b='x.csv'), {'c': 'x.csv'}),
            (files(a='x.csv'), {'c': 'x.csv', 'd': 'x.csv'}),
        ]:
            with self.assertRaises(ValueError):
                general.match(existing, {}, names, {}, {}, Mock())

    def test_explicit_and_same_id_matching(self):
        existing = files(a='old.csv', b='b.csv')
        self.assertEqual(general.match(existing, {}, {'c': 'new.csv', 'b': 'changed.csv'},
                                       {}, {'c': 'a'}, Mock()), {'a': 'c', 'b': 'b'})
        with self.assertRaises(ValueError):
            general.match(existing, {}, {'c': 'x.csv'}, {}, {'c': 'missing'}, Mock())

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'identity.csv'
            path.write_text('source_filename,release_filename,target_synapse_id,dictionary_group\n'
                            'export.csv,participants.csv,synOld,participants\n')
            result = general.prepare(None, files(synNew='export.csv'), directory,
                                     {'identity_manifest': str(path)}, Mock())
            self.assertEqual(result, ({'synNew': 'participants.csv'}, {},
                                      {'synNew': 'participants'}, {'synNew': 'synOld'}))

    def test_extracted_name_unique_and_extension_preserved(self):
        services = Mock()
        services.download_file_for_analysis.return_value = '/tmp/input.csv'
        services.load_metadata_file.return_value = [{'Name': 'visits'}, {'Name': 'visits'}]
        result = general.prepare(None, files(a='export.csv'), '.', {'name_column': 'Name'}, services)
        self.assertEqual(result[0], {'a': 'visits.csv'})
        services.load_metadata_file.return_value.append({'Name': 'labs'})
        with self.assertRaises(ValueError):
            general.prepare(None, files(a='export.csv'), '.', {'name_column': 'Name'}, services)

    def test_all_als_uses_form_extraction(self):
        services = Mock()
        services.build_staging_form_map.return_value = ({}, {'a': 'Form.csv'}, {}, {'a': 'view'})
        workflow = get_workflow('all_als')
        with patch('synapse_dataset_manager.updates.workflows.all_als.all_als_preflight.load_dictionary',
                   return_value={'view': {'display_name': 'view', 'fields': set()}}), \
             patch('synapse_dataset_manager.updates.workflows.all_als.all_als_preflight.validate', return_value=[]) as validate:
            self.assertEqual(workflow.prepare(None, files(a='raw.csv'), '/tmp', {
                'data_dict_path': '/tmp/dictionary.csv',
                'all_als': {'phi_pii_columns_file': '/tmp/policy.yaml'},
            }, services), ({'a': 'Form.csv'}, {}, {'a': 'view'}, {}))
        services.build_staging_form_map.assert_called_once_with(
            None, files(a='raw.csv'), '/tmp', extract_form_names=True,
        )
        validate.assert_called_once()

    def test_all_als_view_disambiguation(self):
        workflow = get_workflow('all_als')
        existing = {'old': {'Form.csv': {'viewName': ['v2']}}}
        staging = files(s1='v1.csv', s2='v2.csv')
        names = {'s1': 'Form.csv', 's2': 'Form.csv'}
        self.assertEqual(workflow.match(existing, staging, names,
                                       {'s1': 'v1', 's2': 'v2'}, {}, cli), {'old': 's2'})
        with self.assertRaises(ValueError):
            workflow.match(files(old='Form.csv'), staging, names,
                           {'s1': 'v1', 's2': 'v2'}, {}, cli)

    def test_all_als_view_match_precedes_fuzzy_form_match(self):
        workflow = get_workflow('all_als')
        services = Mock()
        services._norm_filename_for_match.side_effect = lambda value: value
        services._fuzzy_match_filename.return_value = ('wrong', 'wrong.csv')
        existing = {'old': {'Eligibility Criteria 2 (ASSESS Control)': {
            'viewName': ['v_ALLALS_AS_ASSEELIGCRIREG2'],
        }}}
        result = workflow.match(
            existing, files(right='v_ALLALS_AS_ASSEELIGCRIREG2.csv', wrong='other.csv'),
            {'right': 'Eligibility Criteria 2 (ASSESS Control).csv',
             'wrong': 'Eligibility Criteria (ASSESS Control).csv'},
            {'right': 'v_ALLALS_AS_ASSEELIGCRIREG2', 'wrong': 'v_ALLALS_AS_ASSEELIGCRIREG'},
            {}, services,
        )
        self.assertEqual(result, {'old': 'right'})
        services._fuzzy_match_filename.assert_not_called()

    def test_all_als_view_identified_form_never_falls_back_to_fuzzy(self):
        workflow = get_workflow('all_als')
        services = Mock()
        services._norm_filename_for_match.side_effect = lambda value: value
        existing = {'old': {'Eligibility Criteria 2 (PREVENT Genetic Testing Sub-Study).csv': {
            'viewName': ['v_ALLALS_PR_PREVELIGCRITGEN'],
        }}}
        result = workflow.match(
            existing, files(other='other.csv'),
            {'other': 'Eligibility Criteria (PREVENT Genetic Testing Sub-Study).csv'},
            {'other': 'v_ALLALS_PR_PREVELIGCRITGEN'}, {}, services,
        )
        self.assertEqual(result, {'old': 'other'})
        # When its canonical view is absent, it remains unmatched rather than
        # letting title similarity select a separate form.
        result = workflow.match(existing, files(other='other.csv'),
                                {'other': 'Eligibility Criteria (PREVENT Genetic Testing Sub-Study).csv'},
                                {'other': 'different_view'}, {}, services)
        self.assertEqual(result, {})
        services._fuzzy_match_filename.assert_not_called()

    def test_manifest_duplicate_sources_and_unsafe_names(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'identity.csv'
            for content in (
                'source_synapse_id,release_filename\na,x.csv\na,y.csv\n',
                'source_synapse_id,release_filename\na,../x.csv\n',
            ):
                path.write_text(content)
                with self.assertRaises(ValueError):
                    general.prepare(None, files(a='export.csv'), directory,
                                    {'identity_manifest': str(path)}, Mock())

    def test_registry_explicit(self):
        self.assertIs(get_workflow('general'), general)
        self.assertIs(get_workflow('biosend_all_als'), biosend_all_als)
        with self.assertRaises(ValueError):
            get_workflow('/tmp/custom.py')

    def test_biosend_all_als_requires_explicit_existing_targets(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'identity.csv'
            with self.assertRaisesRegex(ValueError, 'related_dataset_ids'):
                biosend_all_als.prepare(None, files(source='catalog.csv'), directory, {}, Mock())
            with self.assertRaisesRegex(ValueError, 'identity-manifest'):
                biosend_all_als.prepare(None, files(source='catalog.csv'), directory,
                                         {'related_dataset_ids': ['related']}, Mock())
            path.write_text('source_synapse_id,target_synapse_id\nsource,target\n')
            names, paths, groups, targets = biosend_all_als.prepare(
                None, files(source='catalog.csv'), directory,
                {'identity_manifest': str(path), 'related_dataset_ids': ['related']}, Mock(),
            )
            self.assertEqual((names, paths, groups, targets),
                             ({'source': 'catalog.csv'}, {}, {}, {'source': 'target'}))
            self.assertEqual(
                biosend_all_als.match(files(target='released.csv'), files(source='catalog.csv'),
                                       names, groups, targets, Mock()),
                {'target': 'source'},
            )
            with self.assertRaisesRegex(ValueError, 'canonical_catalog_entity_id'):
                biosend_all_als.prepare(
                    None, files(source='catalog.csv'), directory,
                    {'identity_manifest': str(path), 'related_dataset_ids': ['related'],
                     'canonical_catalog_entity_id': 'other'}, Mock(),
                )


class FileTypeTests(unittest.TestCase):
    def test_multi_subject_clinical_config_uses_record_set_schema(self):
        self.assertEqual(
            cli.detect_file_type('v_ALLALS_AS_subjects.csv',
                                 all_schemas={'ClinicalFile': {}, 'ClinicalRecordSetFile': {}},
                                 dataset_config={'dataset_type': 'Clinical', 'subject_file_type': 'multi'}),
            'ClinicalRecordSetFile',
        )


class CountTests(unittest.TestCase):
    def test_participant_count_is_unique_across_longitudinal_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'demographics.csv'
            path.write_text('NeuroGUID,visit\nA,baseline\nA,month_3\nB,baseline\n')
            result = cli.fill_counts_from_file_contents(
                {'participant_count': None, 'recordCount': None}, str(path), 'NeuroGUID'
            )
        self.assertEqual(result['participant_count'], 2)
        self.assertEqual(result['recordCount'], 3)

    def test_participant_count_falls_back_to_subject_id(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'demographics.csv'
            path.write_text('SubjectID,visit\nA,baseline\nA,month_3\nB,baseline\n')
            result = cli.fill_counts_from_file_contents(
                {'participant_count': None}, str(path), 'NeuroGUID'
            )
        self.assertEqual(result['participant_count'], 2)


class DictionaryTests(unittest.TestCase):
    def test_custom_columns_and_groups(self):
        mapping = build_mapping('unused', {'dictionary_group_column': 'Table',
                                          'dictionary_field_column': 'Variable'},
                                lambda _: [{'Table': 'patients', 'Variable': 'id'}])
        self.assertEqual(mapping['_groups'], {'patients': {}})
        self.assertNotIn('_views', mapping)
        self.assertIn('id', mapping)

    def test_group_mapping_round_trip_and_merge(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'mapping.dict')
            mapping = {'_groups': {'a': {'species': 'human'}}}
            with contextlib.redirect_stdout(io.StringIO()):
                cli.write_mapping_file(path, mapping)
                self.assertEqual(cli.load_mapping_dict(path), mapping)
                merged = cli.merge_into_existing_mapping(path, {'_groups': {'a': {}, 'b': {}}})
            self.assertEqual(merged['_groups'], {'a': {'species': 'human'}, 'b': {}})

    def test_missing_columns_fail(self):
        with self.assertRaises(ValueError):
            build_mapping('unused', {'dictionary_group_column': 'Table'},
                          lambda _: [{'Field': 'id'}])

    def test_group_annotations_exact_and_preserve_existing(self):
        mapping = {'_groups': {'Patients': {'species': 'human', 'disease': 'ALS'}}}
        original = {'species': 'mouse', 'disease': ''}
        self.assertEqual(apply_group_annotations(original, 'Patients', mapping),
                         {'species': 'mouse', 'disease': 'ALS'})
        self.assertEqual(apply_group_annotations(original, 'patients', mapping), original)


class WorkflowIntegrationTests(unittest.TestCase):
    def test_general_phase_one_generated_output(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Mock(ANNOTATIONS_DIR=directory, SCHEMA_BASE_PATH='unused',
                          FIELD_MIGRATIONS_PATH='unused', VERBOSE=False)
            config.get_dataset_config.return_value = {}
            syn = Mock()
            syn.get.return_value.name = 'Example'
            args = argparse.Namespace(dataset_id='dataset', staging_folder=['folder'])
            with contextlib.ExitStack() as stack:
                for name, value in {
                    'get_all_schemas': {}, 'connect_to_synapse': syn,
                    'enumerate_dataset_files': files(old='participants.csv'),
                    'enumerate_folder_files': files(new='participants.csv', added='visits.csv'),
                    'load_field_migrations': {}, 'detect_file_type': 'File',
                    'create_annotation_template': {}, 'get_field_type_map': {},
                }.items():
                    stack.enter_context(patch.object(cli, name, return_value=value))
                download = stack.enter_context(patch.object(cli, 'download_file_for_analysis'))
                stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
                cli.handle_update_workflow(args, config)
                download.assert_not_called()
            generated = json.loads((Path(directory) / 'Example_update_annotations.json').read_text())
            self.assertEqual(generated['old']['participants.csv']['_staging_id'], 'new')
            self.assertEqual(generated['added']['visits.csv']['_staging_id'], 'added')

    def test_phase_two_preflight_prevents_writes(self):
        for conflict in (True, False):
            with self.subTest(conflicting_sources=conflict), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'annotations.json'
                annotations = ({'old': {'a.csv': {'_staging_id': 'staged'}}}
                               if conflict else files(added='a.csv'))
                path.write_text(json.dumps(annotations))
                config = Mock(DRY_RUN=False, VERBOSE=False)
                config.get_dataset_config.return_value = {}
                args = argparse.Namespace(dataset_id='dataset', annotations_file=str(path),
                                          skip_validation=True,
                                          local_files_dir='/tmp' if conflict else None)
                with contextlib.ExitStack() as stack:
                    for name, value in {
                        'get_all_schemas': {}, 'connect_to_synapse': Mock(),
                        'enumerate_dataset_files': files(old='a.csv'),
                    }.items():
                        stack.enter_context(patch.object(cli, name, return_value=value))
                    backend = stack.enter_context(patch(
                        'synapse_dataset_manager.updates.operations.SynapseOperations'))
                    stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
                    with self.assertRaises(ValueError):
                        cli.handle_update_workflow(args, config)
                    backend.return_value.apply.assert_not_called()

    def test_verification_failure_is_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'annotations.json'
            path.write_text(json.dumps(files(old='a.csv')))
            config = Mock(DRY_RUN=False, VERBOSE=False)
            config.get_dataset_config.return_value = {}
            args = argparse.Namespace(dataset_id='dataset', annotations_file=str(path),
                                      skip_validation=True)
            with contextlib.ExitStack() as stack:
                for name, value in {
                    'get_all_schemas': {}, 'connect_to_synapse': Mock(),
                    'enumerate_dataset_files': files(old='a.csv'),
                }.items():
                    stack.enter_context(patch.object(cli, name, return_value=value))
                stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
                runner = stack.enter_context(patch(
                    'synapse_dataset_manager.updates.engine.run_update',
                    side_effect=RuntimeError('Update incomplete'),
                ))
                with self.assertRaisesRegex(RuntimeError, 'Update incomplete'):
                    cli.handle_update_workflow(args, config)
                runner.assert_called_once()


if __name__ == '__main__':
    unittest.main()
