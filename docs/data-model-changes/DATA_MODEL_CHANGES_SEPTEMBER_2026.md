# Data Model Changes — September 2026

This report summarizes data-model work recorded in Git history during September 2026.

## Biomarker Dataset and File Model

Commit `e195e6a` added the biomarker data model and its generated artifacts:

- `BiomarkerDataset`
- `BiomarkerFile`
- biomarker assay targets and attributes
- biomarker data types, platforms, and related reference values
- vendor and annotation updates used by biomarker datasets

The commit also added the `ALL_ALS_Biomarker` mapping and dataset/file annotation artifacts and regenerated the affected JSON Schemas and LinkML outputs.

## Related Repository Changes

The September release work included mapping dictionaries, dataset/file annotations, and schema updates needed to publish ALL ALS biomarker datasets.

## Verification

The source changes were accompanied by regenerated `ALS.jsonld`, `dist/`, and biomarker schemas under `json-schemas/`. Future changes should rebuild the affected targets and run schema validation.
