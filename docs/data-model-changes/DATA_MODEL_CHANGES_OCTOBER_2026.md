# Data Model Changes — October 2026

This report summarizes data-model work recorded in Git history during October 2026.

## Dataset Categories

Commit `68d04c3` added `dataCategory` to `BaseDataset`, making the attribute available to all dataset classes. It added shared data-category definitions, mappings, and generated schema updates.

## Clinical Trial Concepts

Commits `09c6658`, `0647da4`, and `16ad9e2` added and refined `clinicalTrialPhase` and related C-Path mappings, including direct enum mappings and the corrected `Phase I Trial` value. NCT identifier mapping support was added at the same time.

## Curation and Controlled Values

Commit `7fbb062` added `Partial or Combined Standardization` to the curation-level enum. Commit `67642f0` updated C-Path mappings and expanded cohort and cohort-type enum values.

## Repository and Annotation Migrations

Commit `7330f84` migrated `originalRepository`/`source` usage to `repository`, updating model outputs, mappings, and annotation templates. It also expanded annotation-renaming behavior to support inherited dataset annotations while preserving the old annotation.

Commits `46d0f16` and `de4cfd8` added and refined AbbVie Olink biomarker annotations and associated data-model/reference updates.

## Related Tooling Changes

October also modularized the Synapse Dataset Manager into a package and introduced reviewed plans, preflight workflows, schema-aware annotation exports, and direct schema-column merging. These changes are documented in the [Synapse Dataset Manager repository](https://github.com/amp-als/synapse_dataset_manager).

## Verification

The model commits regenerated `ALS.jsonld`, `dist/`, and affected schemas under `json-schemas/`. Future changes should rebuild the affected targets and run schema validation.
