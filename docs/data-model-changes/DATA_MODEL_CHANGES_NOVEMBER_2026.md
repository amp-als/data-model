# Data Model Changes — November 2026

This report summarizes data-model work recorded in Git history during November 2026.

## ALL ALS Clinical Release Updates

Commit `937f8a9` recorded the September and October ALL ALS clinical data updates, including changes to clinical domains and generated model artifacts. It added release-specific mappings, annotations, manifests, preflight records, and rebuilt affected clinical schemas.

## ALL ALS NfL and Biomarker Updates

Commit `9e68677` added the ALL ALS NfL dataset release and Trehalose preflight artifacts. The model updates included biomarker assay-target and platform values, a vendor value, and the necessary generated schema changes.

## Related Model and Workflow Changes

November work also added or expanded:

- staged-tabular date and PHI/PII screening configuration
- file and dataset rebuild support
- explicit ALL ALS file matching manifests
- preflight and release verification tests

These workflow changes are not themselves schema changes, but they support safe application of the November data-model and annotation updates.

## Verification

The relevant commits regenerated `ALS.jsonld`, `dist/`, and affected schemas under `json-schemas/`. Future changes should rebuild the affected targets and run schema validation.
