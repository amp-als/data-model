# Data Model Changes — August 2026

This report summarizes data-model work recorded in Git history during August 2026.

## Major Changes

### GEO and SRA schemas

Commit `e3a5f19` added dedicated GEO and SRA dataset/file schemas under `modules/geo_sra/`, including archive-specific identifiers and generated JSON Schemas. The Makefile and shared properties/enums were updated to include the new schema families.

### Clinical schema refinements

Commit `00bc54c` moved site-of-onset concepts into slots used by file schemas and updated the clinical model, mappings, and generated artifacts.

### Speech data model

Commit `065234d` added the ALL ALS Speech dataset/file model, including speech-specific dataset and file classes, clinical assessment concepts, metadata-schema templates, mappings, and generated schemas.

### File-level versus record-level schemas

Commit `c29dd44` split clinical and omic file schemas into record-set and file-set variants. This distinguishes aggregate/record-level files from subject/file-level files and added:

- `ClinicalRecordSetFile`
- `ClinicalFileSetFile`
- `OmicRecordSetFile`
- `OmicFileSetFile`

The corresponding Makefile targets and generated schemas were updated.

## Related Repository Changes

August also introduced substantial schema-aware annotation and mapping updates for ALL ALS releases, plus [Synapse Dataset Manager](https://github.com/amp-als/synapse_dataset_manager) support for staged-version uploads and deletion workflows.

## Verification

The commits regenerated `ALS.jsonld`, `dist/`, and affected files under `json-schemas/`. Future changes should rebuild the affected targets and run the repository's schema validation commands.
