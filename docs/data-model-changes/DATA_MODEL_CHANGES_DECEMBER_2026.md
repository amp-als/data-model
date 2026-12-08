# Data Model Changes — December 2026

This document records the BioSEND catalog and related data-model/schema-generation changes made in December 2026.

## BioSEND Clinical Catalog Support

- Added the canonical `vendor` slot to `ClinicalFile`, making it available to both `ClinicalRecordSetFile` and `ClinicalFileSetFile`.
- Added `BioSEND` to the shared `VendorEnum` in `modules/reference/vendors.yaml`.
- Added `SpecimenTypeMixin` to `ClinicalRecordSetFile`, exposing `biospecimenType` and `cellType` for aggregate clinical biospecimen inventories.
- Added canonical `PBMC` to `BiospecimenTypeEnum` in `modules/shared/common-enums.yaml`.
- Consolidated the duplicate `BiospecimenTypeEnum` definition from `modules/entities/Biospecimen.yaml` into the shared enum file, retaining legacy values required by existing annotations.

## Generated Schema Infrastructure

- Added centralized `NestedSchemas` Makefile generation for every file-schema wrapper.
- Generated wrappers for concrete record-set and file-set schemas, including `ClinicalRecordSetFileNested.json`.
- Updated JSON Schema LSP documentation to reference wrappers in `json-schemas/`, rather than annotation directories.

## Verification

Affected schemas and generated artifacts were rebuilt with `mamba run -n amp-als make -B all`. The BioSEND clinical catalog annotation template validates against `ClinicalRecordSetFileNested.json`.
