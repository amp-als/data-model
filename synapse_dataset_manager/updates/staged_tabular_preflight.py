"""Profile-selected, dictionary-independent staged-tabular safety checks.

The universal gate deliberately knows nothing about dataset view names.  Optional
view discovery is a separate, review-gated dictionary comparison so a header
similarity can never become an implicit file-to-view assignment.
"""

import csv
from datetime import date, datetime
import json
from pathlib import Path
import re

import yaml


# Complete dates only. A bare year is a review warning, not a blocking finding.
_ISO_DATE = re.compile(r'(?<!\d)(?:19|20)\d{2}[-/.](?:0?[1-9]|1[0-2])[-/.](?:0?[1-9]|[12]\d|3[01])(?!\d)')
_SLASH_DATE = re.compile(r'(?<!\d)(?:0?[1-9]|1[0-2])[-/](?:0?[1-9]|[12]\d|3[01])[-/](?:19|20)\d{2}(?!\d)')
_TEXT_DATE = re.compile(
    r'(?i)(?<!\w)(?:(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|'
    r'jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+'
    r'\d{1,2}(?:st|nd|rd|th)?[,]?\s+(?:19|20)\d{2}|\d{1,2}\s+'
    r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|'
    r'aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+(?:19|20)\d{2})(?!\w)'
)
_BARE_YEAR = re.compile(r'(?<![\w\d])(19\d{2}|20\d{2})(?![\w\d])')
_TABULAR_SUFFIXES = frozenset({'.csv', '.tsv', '.txt', '.xlsx'})


def normalize(value):
    """Conservative comparison key for headers and explicitly named views."""
    value = str(value or '').lstrip('\ufeff').strip().casefold()
    return re.sub(r'[\s_-]+', '_', value).strip('_')


def _unique(values, label):
    result, seen = [], set()
    for value in values or []:
        key = normalize(value)
        if not key:
            raise ValueError(f'{label} cannot contain an empty value')
        if key in seen:
            raise ValueError(f'{label} contains duplicate normalized value {key!r}')
        seen.add(key)
        result.append(key)
    return result


def is_tabular(path_or_name):
    return Path(path_or_name).suffix.lower() in _TABULAR_SUFFIXES


def _txt_delimiter(path):
    """Return an unambiguous .txt delimiter without guessing from source values."""
    with open(path, newline='', encoding='utf-8-sig') as stream:
        header = stream.readline()
    has_comma, has_tab = ',' in header, '\t' in header
    if has_comma == has_tab:
        raise ValueError(
            f'Cannot determine an unambiguous delimiter for .txt file {Path(path).name}; '
            'use a .csv or .tsv extension'
        )
    return '\t' if has_tab else ','


def _tabular_rows(path):
    """Return headers and an iterator of values; callers must not log values."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in ('.csv', '.tsv', '.txt'):
        stream = open(path, newline='', encoding='utf-8-sig')
        delimiter = _txt_delimiter(path) if suffix == '.txt' else (',' if suffix == '.csv' else '\t')
        reader = csv.reader(stream, delimiter=delimiter)
        headers = next(reader, [])

        def rows():
            try:
                yield from reader
            finally:
                stream.close()

        return headers, rows()
    if suffix == '.xlsx':
        try:
            import openpyxl
            workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
        except ImportError as error:
            raise ValueError(f'Cannot inspect Excel file {path}: openpyxl is required') from error
        sheet_rows = workbook.active.iter_rows(values_only=True)
        headers = list(next(sheet_rows, []) or [])

        def rows():
            try:
                yield from sheet_rows
            finally:
                workbook.close()

        return headers, rows()
    raise ValueError(f'Unsupported staged-tabular preflight file type: {path.name}')


def read_headers(path, *, allow_leading_empty_index=False, return_index_warning=False):
    """Read normalized headers without retaining or logging source values."""
    headers, rows = _tabular_rows(path)
    try:
        next(rows, None)
    finally:
        close = getattr(rows, 'close', None)
        if close:
            close()
    normalized = [normalize(header) for header in headers]
    ignored_index = False
    if allow_leading_empty_index and normalized and not normalized[0]:
        normalized, ignored_index = normalized[1:], True
    normalized = _unique(normalized, f'headers in {Path(path).name}')
    if not normalized:
        raise ValueError(f'No substantive headers found in {Path(path).name}')
    return (normalized, ignored_index) if return_index_warning else normalized


def load_policy(path):
    try:
        with open(path) as stream:
            policy = yaml.safe_load(stream) or {}
    except FileNotFoundError as error:
        raise ValueError(f'PHI/PII policy file not found: {path}') from error
    if policy.get('version') != 1 or not isinstance(policy.get('forbidden_columns'), list):
        raise ValueError('PHI/PII policy must have version: 1 and forbidden_columns list')
    return set(_unique(policy['forbidden_columns'], 'forbidden_columns'))


def load_date_policy(path):
    """Load the shared date policy format; universal scanning uses ``all_files`` only."""
    try:
        with open(path) as stream:
            policy = yaml.safe_load(stream) or {}
    except FileNotFoundError as error:
        raise ValueError(f'Date-screening policy file not found: {path}') from error
    allowed = policy.get('allowed_columns')
    if policy.get('version') != 1 or not isinstance(allowed, dict):
        raise ValueError('Date-screening policy must have version: 1 and allowed_columns mapping')
    if (set(allowed) - {'all_files', 'by_view', 'by_view_prefix'}
            or not isinstance(allowed.get('all_files', []), list)
            or not isinstance(allowed.get('by_view', {}), dict)
            or not isinstance(allowed.get('by_view_prefix', {}), dict)):
        raise ValueError('Date-screening policy allowed_columns must contain all_files list and/or by_view/by_view_prefix mappings')
    return {
        'all_files': set(_unique(allowed.get('all_files', []), 'date allowed all_files columns')),
        'by_view': {normalize(view): set(_unique(columns, f'date allowed columns for {view!r}'))
                    for view, columns in allowed.get('by_view', {}).items()},
        'by_view_prefix': {normalize(prefix): set(_unique(columns, f'date allowed columns for view prefix {prefix!r}'))
                           for prefix, columns in allowed.get('by_view_prefix', {}).items()},
    }


def _has_complete_date(value):
    if isinstance(value, (datetime, date)):
        return True
    return isinstance(value, str) and bool(_ISO_DATE.search(value) or _SLASH_DATE.search(value) or _TEXT_DATE.search(value))


def _has_bare_year(value):
    return isinstance(value, str) and bool(_BARE_YEAR.search(value))


def _format_locations(locations, *, include_values=False):
    if include_values:
        return f'{len(locations)} cells (' + '; '.join(f'row {row}: {value!r}' for row, value in locations) + ')'
    rows = ', '.join(str(row) for row in locations[:10])
    extra = f'; +{len(locations) - 10} more' if len(locations) > 10 else ''
    return f'{len(locations)} cells (rows {rows}{extra})'


def _scan_date_values(path, *, allowed_columns, allow_leading_empty_index, include_values=False):
    headers, rows = _tabular_rows(path)
    normalized = [normalize(header) for header in headers]
    if allow_leading_empty_index and normalized and not normalized[0]:
        normalized, offset = normalized[1:], 1
    else:
        offset = 0
    dates, years = {}, {}
    try:
        for row_number, row in enumerate(rows, 2):
            for column, value in zip(normalized, row[offset:]):
                if not column or value is None or value == '' or column in allowed_columns:
                    continue
                if _has_complete_date(value):
                    dates.setdefault(column, []).append((row_number, value) if include_values else row_number)
                elif _has_bare_year(value):
                    years.setdefault(column, []).append((row_number, value) if include_values else row_number)
    finally:
        close = getattr(rows, 'close', None)
        if close:
            close()
    return dates, years


def _write_report(path, failures, warnings, file_count):
    lines = ['# Staged Tabular Preflight Report', '', f'**Status:** {"Failed" if failures else "Passed"}', '',
             f'**Staged tabular files checked:** {file_count}', '']
    if failures:
        lines.extend(['## Blocking findings', ''])
        for filename, issues in failures:
            lines.extend([f'### `{filename}`', ''])
            lines.extend(f'- {issue}' for issue in issues)
            lines.append('')
    if warnings:
        lines.extend(['## Warnings', ''])
        lines.extend(f'- {warning}' for warning in warnings)
        lines.append('')
    if not failures and not warnings:
        lines.extend(['No blocking findings or warnings.', ''])
    report = Path(path)
    try:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text('\n'.join(lines), encoding='utf-8')
    except OSError as error:
        raise ValueError(f'Could not write staged-tabular preflight report: {error}') from error


def validate(paths, settings):
    """Run view-independent header/PHI/date checks, then raise grouped failures."""
    forbidden = load_policy(settings['phi_pii_columns_file'])
    date_policy = load_date_policy(settings['date_screening_policy_file'])
    allowed_dates = date_policy['all_files'] | set(_unique(settings.get('allowed_date_columns', []), 'date allowed columns'))
    if forbidden & allowed_dates:
        raise ValueError(f'Staged-tabular preflight configuration conflicts with PHI/PII policy: {sorted(forbidden & allowed_dates)}')
    allow_index = settings.get('allow_leading_empty_index', True)
    include_values = settings.get('include_violation_values', False)
    failures, warnings = [], []
    for source, path in paths.items():
        filename, issues = Path(path).name, []
        try:
            headers, ignored_index = read_headers(path, allow_leading_empty_index=allow_index, return_index_warning=True)
            header_set = set(headers)
            if ignored_index:
                warnings.append(f'{filename}: ignored leading unnamed row-index column')
            bad_headers = sorted(header_set & forbidden)
            if bad_headers:
                issues.append('forbidden PHI/PII headers: ' + ', '.join(bad_headers))
            dates, years = _scan_date_values(path, allowed_columns=allowed_dates,
                                             allow_leading_empty_index=allow_index,
                                             include_values=include_values)
            if dates:
                issues.append('disallowed date values: ' + '; '.join(
                    f'{column}: {_format_locations(rows, include_values=include_values)}'
                    for column, rows in sorted(dates.items())))
            for column, rows in sorted(years.items()):
                warnings.append(f'{filename}: standalone year warning in {column}: '
                                f'{_format_locations(rows, include_values=include_values)}')
        except Exception as error:
            issues.append(f'file could not be fully validated: {error}')
        if issues:
            failures.append((filename, issues))
    if settings.get('preflight_report'):
        _write_report(settings['preflight_report'], failures, warnings, len(paths))
    if failures:
        lines = ['Staged-tabular preflight failed']
        for filename, issues in failures:
            lines.append(f'\n{filename}')
            lines.extend(f'  - {issue}' for issue in issues)
        if warnings:
            lines.extend(['\nWarnings'] + [f'  - {warning}' for warning in warnings])
        raise ValueError('\n'.join(lines))
    return warnings


def load_dictionary_views(path, *, view_column='View Name', field_column='Field'):
    """Read only dictionary view/header structure needed for explicit review mapping."""
    path = Path(path)
    if path.suffix.lower() == '.csv':
        with open(path, newline='', encoding='utf-8-sig') as stream:
            rows = list(csv.DictReader(stream))
    elif path.suffix.lower() == '.xlsx':
        try:
            import openpyxl
            workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
        except ImportError as error:
            raise ValueError(f'Cannot inspect Excel dictionary {path}: openpyxl is required') from error
        try:
            values = workbook.active.iter_rows(values_only=True)
            headers = next(values, None)
            rows = [dict(zip(headers or [], row)) for row in values]
        finally:
            workbook.close()
    else:
        raise ValueError(f'Unsupported staged-tabular dictionary type: {path.name}')
    if not rows or view_column not in rows[0] or field_column not in rows[0]:
        raise ValueError(f'Data dictionary requires {view_column!r} and {field_column!r} columns')
    views, current_view = {}, None
    for number, row in enumerate(rows, 2):
        raw_view, raw_field = str(row.get(view_column) or '').strip(), str(row.get(field_column) or '').strip()
        if raw_view:
            current_view = normalize(raw_view)
            if not current_view:
                raise ValueError(f'Dictionary row {number}: empty normalized view name')
            entry = views.setdefault(current_view, {'display_name': raw_view, 'fields': set()})
            if entry['display_name'] != raw_view:
                raise ValueError(f'Dictionary row {number}: conflicting spellings for view {current_view!r}')
        if raw_field:
            if not current_view:
                raise ValueError(f'Dictionary row {number}: field appears before a view name')
            views[current_view]['fields'].add(normalize(raw_field))
    if not views:
        raise ValueError('Data dictionary contains no views')
    return views


def _dictionary_candidates(headers, views):
    header_set = set(headers)
    return [{'view': value['display_name'],
             'missing_dictionary_headers': sorted(value['fields'] - header_set),
             'extra_file_headers': sorted(header_set - value['fields'])}
            for _, value in sorted(views.items())]


def write_discovery_manifest(paths, dictionary_path, manifest_path, *, dictionary=None):
    """Write a non-overwriting draft; candidate lists never select a view automatically."""
    output = Path(manifest_path)
    if output.exists():
        raise ValueError(f'Discovery manifest already exists: {output}')
    dictionary = dictionary or load_dictionary_views(dictionary_path)
    mappings = []
    for source, path in sorted(paths.items(), key=lambda item: Path(item[1]).name.casefold()):
        headers = read_headers(path)
        mappings.append({'source_id': str(source), 'source_filename': Path(path).name, 'view': None,
                         'header_candidates': _dictionary_candidates(headers, dictionary)})
    document = {'version': 1, 'status': 'draft', 'dictionary_path': str(dictionary_path),
                'review_note': 'Select exact views manually, then set status to approved. No candidate is an automatic mapping.',
                'mappings': mappings}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, indent=2) + '\n', encoding='utf-8')


def validate_approved_manifest(paths, dictionary_path, manifest_path):
    """Enforce exact dictionary coverage only for reviewed, explicit mappings."""
    manifest = Path(manifest_path)
    try:
        document = json.loads(manifest.read_text(encoding='utf-8'))
    except FileNotFoundError as error:
        raise ValueError(f'Discovery manifest not found: {manifest}') from error
    except json.JSONDecodeError as error:
        raise ValueError(f'Discovery manifest is not valid JSON: {error}') from error
    if document.get('version') != 1 or document.get('status') != 'approved' or not isinstance(document.get('mappings'), list):
        raise ValueError('Discovery manifest must have version: 1, status: "approved", and mappings list')
    views = load_dictionary_views(dictionary_path)
    paths_by_id = {str(source): path for source, path in paths.items()}
    paths_by_name = {}
    for source, path in paths_by_id.items():
        paths_by_name.setdefault(Path(path).name, []).append(source)
    mapped, failures = set(), []
    for item in document['mappings']:
        if not isinstance(item, dict):
            raise ValueError('Discovery manifest mappings must be objects')
        source, filename, raw_view = item.get('source_id'), item.get('source_filename'), item.get('view')
        if source is not None:
            source = str(source)
            if source not in paths_by_id:
                raise ValueError(f'Discovery manifest names unknown staged source: {source!r}')
            if filename != Path(paths_by_id[source]).name:
                raise ValueError(f'Discovery manifest filename does not match staged source {source!r}')
        else:
            candidates = paths_by_name.get(filename, [])
            if len(candidates) != 1:
                raise ValueError(f'Discovery manifest filename must resolve to exactly one staged file: {filename!r}')
            source = candidates[0]
        if source in mapped:
            raise ValueError(f'Discovery manifest maps file more than once: {filename!r}')
        if not isinstance(raw_view, str) or not raw_view.strip():
            raise ValueError(f'Discovery manifest requires an explicit view for {filename!r}')
        view = views.get(normalize(raw_view))
        if not view:
            raise ValueError(f'Discovery manifest names unknown dictionary view {raw_view!r}')
        mapped.add(source)
        headers = set(read_headers(paths_by_id[source]))
        extras, missing = sorted(headers - view['fields']), sorted(view['fields'] - headers)
        if extras or missing:
            issues = []
            if extras:
                issues.append('file headers absent from dictionary: ' + ', '.join(extras))
            if missing:
                issues.append('dictionary headers absent from file: ' + ', '.join(missing))
            failures.append((filename, view['display_name'], issues))
    missing_sources = sorted(set(paths_by_id) - mapped)
    if missing_sources:
        raise ValueError('Discovery manifest does not map staged source(s): ' + ', '.join(missing_sources))
    if failures:
        lines = ['Staged-tabular dictionary preflight failed']
        for filename, view, issues in failures:
            lines.append(f'\n{filename} → {view}')
            lines.extend(f'  - {issue}' for issue in issues)
        raise ValueError('\n'.join(lines))
