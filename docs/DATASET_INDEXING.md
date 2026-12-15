# Dataset indexing with Synapse Dataset Manager

This repository does not index datasets itself. It defines the LinkML model and builds the JSON Schemas that the [Synapse Dataset Manager](https://github.com/amp-als/synapse_dataset_manager) uses to create schema-aware Synapse Dataset tables and staging-folder entity views. Those queryable tables are the dataset indexes.

## Responsibilities

| Repository | Responsibility |
| --- | --- |
| `data-model` | Defines fields and enums in `modules/` and generates `json-schemas/*.json`. |
| `synapse_dataset_manager` | Creates and maintains Dataset/entity-view indexes, deriving their file-level columns from the generated schemas. |

A Synapse Dataset table has one row per member file, so the manager resolves a dataset type to its concrete **File** schema when it builds index columns (for example, `SpeechDataset` uses `SpeechFile`). It can also create a staging-folder entity view during dataset creation to validate the same file annotations before release.

## Schema handoff

1. Build the relevant schemas in this repository (for example, `mamba run -n amp-als make OmicDataset OmicFileSetFile`).
2. Make the generated `json-schemas/` directory available to the manager working directory, as described in the manager's [configuration and schemas guide](https://github.com/amp-als/synapse_dataset_manager#configuration-and-schemas).
3. Use the manager's documented dataset-creation workflow. It creates the staging-folder validation entity view by default; its index columns are derived from the selected concrete file schema.
4. For an existing Dataset, use the manager's documented column-reordering workflow to add, order, and verify columns from the current schema.

See the manager's [dataset and entity-view indexing reference](https://github.com/amp-als/synapse_dataset_manager/blob/main/docs/QUICK_REFERENCE.md#10-create-dataset--type-entity-view-and-multi-schema-columns) for operational commands and safeguards. This document intentionally records only the model-to-manager contract; manager installation, credentials, and Synapse write procedures are maintained in that repository.
