# ALS Data Model

A LinkML-based data model for the AMP-ALS Knowledge Portal, designed to harmonize and standardize metadata from multiple ALS research data sources.

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Data Model Architecture](#data-model-architecture)
- [Multi-Source Support](#multi-source-support)
- [Build Artifacts](#build-artifacts)
- [Data Mappings](#data-mappings)
- [Dataset Indexing](#dataset-indexing)
- [Development](#development)
- [Repository Hygiene](#repository-hygiene)
- [Contributing](#contributing)

## Overview

This repository contains a comprehensive data model for ALS (Amyotrophic Lateral Sclerosis) research data, built using the LinkML framework. The model supports:

- **Multi-source data integration** from various research platforms and databases
- **Standardized metadata schemas** for datasets, subjects, biospecimens, and assays
- **Flexible mapping system** to transform source-specific data into standardized formats
- **Multiple output formats** including JSON-LD, JSON Schema, YAML, and Turtle RDF

## Quick Start

### Prerequisites

- [Micromamba](https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html), Mamba, or Conda installed
- Git (the setup script clones the repository-local `retold` build tool when needed)

### Basic Usage

```bash
# Activate the environment
source ~/miniforge3/etc/profile.d/conda.sh
conda activate amp-als

# Build all generated artifacts
make all

# Build specific artifacts
make ALS.jsonld        # Main JSON-LD output
make dist/ALS.yaml     # LinkML YAML output
make ALS.ttl           # Turtle RDF output under dist/
make linkml_jsonld     # LinkML JSON-LD output under dist/

# Build JSON schemas (use concrete schema targets for file types)
make Dataset
make ClinicalDataset
make OmicDataset
make BiomarkerDataset
make ClinicalRecordSetFile
make ClinicalFileSetFile
make OmicRecordSetFile
make OmicFileSetFile
make BiomarkerFile
make GEODataset
make GEOFile
make SRADataset
make SRAFile
make SpeechDataset
make SpeechFile
make MetadataSchema
make NestedSchemas       # Generate nested wrappers for file schemas

# Force rebuild
make -B
```

## Project Structure

The project follows a hierarchical module organization that reflects the logical relationships between schemas:

```
├── modules/                           # Source schema definitions (hierarchical organization)
│   ├── portal/                        # 🎯 TOP LEVEL: Portal schemas for AMP-ALS
│   │   ├── Dataset.yaml              # Portal dataset schema
│   │   └── File.yaml                 # Portal file schema
│   │
│   ├── base/                          # 🏗️ FOUNDATION: Abstract base classes
│   │   ├── BaseDataset.yaml          # Abstract base for all dataset types
│   │   └── BaseFile.yaml             # Abstract base for all file types
│   │
│   ├── mixins/                        # 🧩 COMPONENTS: Reusable attribute mixins
│   │   ├── CommonMixins.yaml         # Cross-cutting mixins (DiseaseMixin, CommonMetadataMixin, SubjectDemographicsMixin, etc.)
│   │   ├── DatasetMixins.yaml        # Clinical + omic dataset mixins (reference slots from props.yaml)
│   │   └── FileMixins.yaml           # Clinical + omic file mixins (reference slots from props.yaml)
│   │
│   ├── datasets/                      # 📊 DATASET TYPES: Domain-specific datasets/files
│   │   ├── ClinicalDataset.yaml
│   │   ├── ClinicalFile.yaml          # Abstract base plus record/file-set classes
│   │   ├── OmicDataset.yaml
│   │   ├── OmicFile.yaml              # Abstract base plus record/file-set classes
│   │   ├── BiomarkerDataset.yaml
│   │   ├── BiomarkerFile.yaml
│   │   ├── SpeechDataset.yaml         # Speech assessment dataset
│   │   ├── SpeechFile.yaml             # Speech file/folder schema
│   │   ├── GEODataset.yaml             # GEO dataset (is_a SRADataset; adds GSE)
│   │   ├── GEOFile.yaml                # GEO file (is_a SRAFile; adds GSE, GSM)
│   │   ├── SRADataset.yaml             # SRA dataset (is_a OmicDataset; adds BioProject)
│   │   └── SRAFile.yaml                # SRA file (is_a OmicFileSetFile; adds archive identifiers)
│   │
│   ├── geo_sra/                       # 🧾 GEO/SRA: NCBI archive identifier slots + mixins
│   │   ├── geo.yaml                   # GSE, GSM + GEO mixins
│   │   └── sra.yaml                   # SRP, SRR, SRS, SRX, BioProject, BioSample + SRA mixins
│   │
│   ├── biomarker/                     # 🧪 Biomarker attributes, assay targets, and data types
│   ├── speech/                        # 🗣️ Speech-specific model components
│   │
│   ├── entities/                      # 🗂️ CORE ENTITIES: Primary domain objects
│   │   ├── Subject.yaml              # Multi-source subject identification
│   │   ├── Biospecimen.yaml          # Biological specimen metadata
│   │   └── ClinicalAssessment.yaml   # Clinical assessment data
│   │
│   ├── clinical/                      # 🏥 CLINICAL DOMAIN: Clinical-specific modules
│   │   ├── assessments/              # Clinical assessment types
│   │   │   ├── assess_generated.yaml          # Auto-generated ASSESS study assessments
│   │   │   ├── demographics.yaml              # Demographic assessments
│   │   │   ├── dynamometry.yaml
│   │   │   ├── electrophysiology.yaml
│   │   │   ├── neurological.yaml
│   │   │   ├── other_generated_assessments.yaml  # Other auto-generated assessments
│   │   │   ├── psychiatric.yaml
│   │   │   ├── speech.yaml
│   │   │   ├── symptoms.yaml                  # Patient-reported symptoms (renamed from symptom-questionnaire.yaml)
│   │   │   └── vital-signs-physical.yaml
│   │   ├── data-management.yaml
│   │   ├── data-types.yaml
│   │   ├── domains.yaml
│   │   ├── genetic-profile.yaml               # Genetic testing, family history (FamilyHistorySubtypeEnum)
│   │   ├── laboratory.yaml
│   │   ├── medical-history.yaml
│   │   ├── phenoconversion.yaml               # Phenoconversion tracking (site_of_onset via SiteOfOnsetEnum)
│   │   ├── study-management.yaml
│   │   ├── treatments.yaml
│   │   └── visits.yaml
│   │
│   ├── omics/                         # 🧬 OMICS DOMAIN: Omics-specific modules
│   │   ├── assays.yaml
│   │   ├── data-types.yaml           # OmicDataTypeEnum (md5, index added)
│   │   ├── parameters.yaml           # AlignmentMethodEnum, LibraryPreparationMethodEnum, VariantTypeEnum, GenomicReferenceEnum
│   │   └── platforms.yaml
│   │
│   ├── reference/                     # 📚 REFERENCE DATA: Standard enums and types
│   │   ├── data-types.yaml
│   │   ├── file-formats.yaml
│   │   ├── sample-types.yaml
│   │   ├── sex.yaml
│   │   ├── species.yaml
│   │   └── vendors.yaml
│   │
│   ├── governance/                    # ⚖️ GOVERNANCE: Policies and compliance
│   │   ├── licenses.yaml
│   │   └── portals.yaml
│   │
│   └── shared/                        # 🔧 SHARED UTILITIES: Common properties
│       ├── analysis-methods.yaml      # AnalysisMethodEnum
│       ├── annotations.yaml
│       ├── common-enums.yaml          # Shared enums
│       ├── data-categories.yaml
│       ├── metadata-schema-template.yaml
│       └── props.yaml                 # Canonical shared portal slots
│
├── mapping/                           # Source-specific .dict mappings and cpath.jsonata
├── json-schemas/                      # Generated JSON schemas for Synapse
├── dist/                              # Compiled artifacts (ALS.yaml, ALS.ttl, etc.)
├── scripts/                           # Utility scripts
├── notebooks/                         # Exploratory notebooks (local use)
├── data/                              # Optional local data (ignored)
├── metadata/                          # Optional local metadata (ignored)
├── retold/                            # Retold tool checkout used by Makefile
├── header.yaml                        # Schema metadata and prefixes
├── Makefile                           # Build automation
└── README.md                          # This file
```

## Data Model Architecture

### Hierarchical Design Philosophy

The ALS data model uses a **hierarchical inheritance architecture** that promotes code reuse, maintainability, and semantic clarity:

```
🎯 portal/Dataset.yaml (Final Portal Schema)
├── inherits from: 🏗️ base/BaseDataset.yaml (Foundation)
├── uses mixins: 🧩 mixins/ClinicalDatasetMixin + OmicDatasetMixin (Components)
├── references: 🗂️ entities/* + 🏥 clinical/* + 🧬 omics/* (Domain Data)
└── builds with: 🔧 shared/* + 📚 reference/* + ⚖️ governance/* (Utilities)
```

#### Key Architectural Principles:

1. **Define everything exactly once**: Every field, enum, and class has a single canonical location. Search before adding.
2. **Canonical portal slots live in `props.yaml`**: Fields shared across portal schemas are centralized in `modules/shared/props.yaml` when they are portal slots. Some mixin-local attributes remain inline where they are specific to that mixin.
3. **Composition over Duplication**: Mixins provide reusable attribute groups; domain-specific overrides use `slot_usage:` rather than re-declaring inline.
4. **Clear Separation**: Each layer has a distinct responsibility — slots define the field, mixins group related fields, classes apply them to a domain.
5. **Semantic Hierarchy**: Structure reflects logical relationships.
6. **Extensibility**: Easy to add new dataset types or portal schemas.

#### Inheritance Flow:

```yaml
# portal/Dataset.yaml (Top Level)
classes:
  Dataset:
    is_a: BaseDataset              # ← Inherits foundation attributes
    mixins: [ClinicalDatasetMixin, OmicDatasetMixin]  # ← Adds domain-specific features
    description: Union dataset for AMP-ALS portal
```

This approach eliminates code duplication while maintaining the flat JSON schema output required by downstream systems.

The same pattern applies to files:

```yaml
# portal/File.yaml (Top Level)
classes:
  File:
    is_a: BaseFile                 # ← Inherits foundation attributes
    mixins: [ClinicalFileMixin, OmicFileMixin, RecordSetFileMixin, FileSetFileMixin,
             SpecimenTypeMixin, SubjectDemographicsMixin]  # ← Composes file features
    description: Union file for AMP-ALS portal
```

### Core Entities

#### Dataset
Represents research datasets with comprehensive metadata including:
- **Identification**: Title, description, creators, contributors
- **Content**: Species, measurement techniques, study types
- **Access**: Licensing, permissions, data use requirements
- **Provenance**: Source organization, publication info, citations

#### Subject
Individual participants or samples with multi-source identification:
- **Global Subject ID**: Source-specific identifier convention combining source, dataset, and subject components; delimiters are determined by the mapping workflow and are not enforced as a single schema pattern
- **Original Subject ID**: Source-specific identifier for traceability
- **Dataset Reference**: Links subjects to their parent datasets
- **Data Source Prefix**: Indicates origin (cpath, als_compute, etc.)

#### Biospecimen
Biological specimen information including:
- Tissue and organ types
- Specimen classification and processing details
- Collection and storage metadata

#### Assay metadata
Assay and experimental-method metadata are represented through slots and enums rather than a standalone `Assay` class:
- Protocol specifications
- Instrument information
- Version tracking for reproducibility

### Module Organization Guide

#### 🎯 **portal/** - Final Portal Schemas
- **Purpose**: Consumer-facing schemas for the AMP-ALS portal
- **Content**: Main entry points that combine base classes with mixins
- **Usage**: Referenced in Makefile targets for JSON schema generation
- **Examples**: `Dataset.yaml` (main portal dataset), `File.yaml` (portal file)

#### 🏗️ **base/** - Foundation Layer  
- **Purpose**: Abstract base classes providing common attributes
- **Content**: Core class definitions marked as `abstract: true`
- **Inheritance**: Extended by dataset types using `is_a: BaseDataset`
- **Examples**: `BaseDataset.yaml` (common dataset attributes)

#### 🧩 **mixins/** - Reusable Components
- **Purpose**: Composable attribute groups for specific domains
- **Content**: Classes marked as `mixin: true`. Most fields are referenced via `slots:` pointing to `props.yaml`; only truly local one-off fields stay as inline `attributes:`.
- **Usage**: Combined in portal schemas using `mixins: [MixinName]`
- **Examples**: `ClinicalDatasetMixin`, `OmicDatasetMixin`, `OmicFileMixin`, `CommonMetadataMixin`

#### 📊 **datasets/** - Domain Dataset Types
- **Purpose**: Specific dataset implementations for different domains
- **Content**: Concrete classes that inherit from base + use mixins
- **Pattern**: `is_a: BaseDataset` + domain-specific attributes
- **Examples**: `ClinicalDataset.yaml`, `OmicDataset.yaml`

#### 🗂️ **entities/** - Core Domain Objects
- **Purpose**: Primary business entities and data structures
- **Content**: Subject, Biospecimen, Assessment schemas
- **Usage**: Referenced across multiple dataset types
- **Examples**: `Subject.yaml` (multi-source subjects), `Biospecimen.yaml`

#### 🏥 **clinical/** - Clinical Domain
- **Purpose**: Clinical research specific schemas and enumerations
- **Content**: Assessment types, medical procedures, study management
- **Organization**: Grouped by functional area (assessments/, treatments.yaml, etc.)

#### 🧬 **omics/** - Omics Domain  
- **Purpose**: Genomics, transcriptomics, and multi-omics schemas
- **Content**: Assay metadata, platforms, protocols, and processing/curation details
- **Usage**: Referenced by omic dataset types and mixins

#### 📚 **reference/** - Standard Reference Data
- **Purpose**: Standardized enumerations and data type definitions
- **Content**: Species, sex, file formats, data types
- **Scope**: Used across multiple domains and dataset types

#### ⚖️ **governance/** - Data Governance
- **Purpose**: Compliance, licensing, and data management policies  
- **Content**: License types, portal classifications, access controls
- **Usage**: Applied to datasets for compliance and access management

#### 🔧 **shared/** - Common Utilities
- **Purpose**: Shared properties and cross-cutting enumerations
- **Content**: `props.yaml` (canonical portal slots), `common-enums.yaml` (shared enums used across domains)
- **Special**: `props.yaml` is the canonical source for reusable portal slots. Only slots marked `in_subset: [portal]` are included in per-schema builds via `relevant_props.yaml`; some mixin-local attributes remain defined inline.

### Benefits of This Organization

- **Clear Hierarchy**: Easy to understand relationships and dependencies
- **Semantic Clarity**: Folder names clearly indicate purpose and scope
- **Maintainability**: Changes propagate correctly through inheritance
- **Extensibility**: Simple to add new domains, mixins, or portal schemas  
- **Build Efficiency**: Makefile can precisely target required modules
- **Developer Experience**: Intuitive navigation and component discovery

## Multi-Source Support

### Supported Data Sources

These prefixes identify the organization, study, repository, or program that originated
or provided the data. `synapse` is the hosting/provenance prefix for datasets whose source
is Synapse itself; Synapse may also host data originating from the other sources below.

| Source | Prefix | What we source from it |
|--------|--------|------------------------|
| Critical Path Institute (C-Path) | `cpath` | Clinical-trial data and associated clinical/regulatory metadata curated through C-Path. |
| ALS Compute | `als_compute` | Computationally produced or analyzed ALS datasets and derived research data. |
| NCBI Gene Expression Omnibus (GEO) | `geo` | Public functional-genomics and gene-expression studies, identified by GEO accessions such as GSE/GSM. |
| NCBI Sequence Read Archive (SRA) | `sra` | Public high-throughput sequencing data, including read and sample records identified by SRA accessions. |
| Target ALS Foundation | `target_als` | ALS research datasets made available through the Target ALS program. |
| Synapse | `synapse` | Datasets whose source/provenance is Synapse; Synapse is also the platform used to publish and manage portal data. |
| ALL ALS | `all_als` | Multimodal ALS study data, including clinical, omics, biomarker, speech, and related research data from the ALL ALS program. |

BioSEND is represented as a clinical biospecimen vendor where applicable, rather than as a
`DataSourceEnum` prefix; see the December 2026 data-model report for that distinction.

### Global Identifier Strategy

Each subject receives a globally unique identifier following the pattern:
```
{data_source_prefix}{dataset_id}{original_subject_id}
```

Examples:
- `cpath_1725_SUBJ001` - Subject SUBJ001 from C-Path dataset 1725
- `als_compute_456_P789` - Subject P789 from ALS Compute dataset 456

This approach ensures:
- **Uniqueness** across all data sources
- **Traceability** back to original identifiers
- **Flexibility** to add new sources without conflicts

## Build Artifacts

The data model is compiled into multiple formats for different use cases:

| Artifact | Description | Use Case |
| -------- | ----------- | -------- |
| `ALS.jsonld` | Main output in schematic-compatible JSON-LD format | Distribution, schematic, Data Curator |
| `json-schemas/*.json` | JSON Schema serializations for entities | Synapse platform, validation |
| `dist/ALS.yaml` | Single LinkML-valid YAML file | LinkML tooling, development |
| `dist/ALS.json` | JSON serialization of the merged LinkML model | LinkML tooling, development |
| `dist/ALS.ttl` | Turtle RDF format | Linked data applications, SPARQL queries |
| `dist/ALS_linkml.jsonld` | LinkML JSON-LD output | LinkML tooling |

### Build Process Flow

```mermaid
graph LR
    A[modules/*.yaml] --> B[retold]
    B --> C[ALS.jsonld]
    A --> L[LinkML]
    L --> J[json-schemas/*.json]
    L --> T[dist/ALS.ttl]
    L --> Y[dist/ALS.yaml]

class B,D tools
    
    %% Legend
    subgraph Legend
        G[Files]
        H[Tools]
    end

style A fill:white,stroke:#333,stroke-width:2px;
style C fill:white,stroke:#333,stroke-width:2px;
style E fill:white,stroke:#333,stroke-width:2px;
style G fill:white,stroke:#333,stroke-width:2px;
style J fill:white,stroke:#333,stroke-width:2px;
style T fill:white,stroke:#333,stroke-width:2px;
style B fill:#aaf,stroke:#333,stroke-width:2px
style D fill:#aaf,stroke:#333,stroke-width:2px
style H fill:#aaf,stroke:#333,stroke-width:2px
style L fill:#aaf,stroke:#333,stroke-width:2px
```

## Data Mappings

### Mapping Architecture

The repository uses more than one mapping format. The mapping method depends on the
source workflow and the shape of the input data:

```mermaid
graph LR
    MODEL["LinkML source model\n(modules/*.yaml)"] --> SCHEMA["Generated schemas\n(json-schemas/)"]
    SOURCE["Source data or metadata"] --> METHOD{"Optional mapping method"}
    METHOD --> JSONATA["JSONata expression\nC-Path only"]
    METHOD --> DICT["Mapping dictionary\n(mapping/*.dict)"]
    JSONATA --> ANNOTATIONS["Dataset/file annotations"]
    DICT --> ANNOTATIONS
    SCHEMA --> VALIDATE["Schema validation"]
    ANNOTATIONS --> VALIDATE
    VALIDATE --> OUTPUT["Validated portal artifacts"]
```

#### JSONata mapping for C-Path

`mapping/cpath.jsonata` is used exclusively by the [C-Path ORCA workflow](https://github.com/Sage-Bionetworks-Workflows/orca-recipes/tree/als-kp-dag-refactor)
to pull and transform data from C-Path. It is not required for the LinkML model or for other
repository workflows. The LinkML source model under `modules/` is compiled into schemas
independently, and mapped output from any workflow should be validated against those generated
schemas.

#### Mapping dictionaries (`.dict`)

`.dict` files are the primary mapping artifacts for many current dataset and file workflows,
including ALL ALS clinical, speech, biomarker, and NfL data, Target ALS, AbbVie Olink, and GEO
ATAC-seq data. They map source columns and values to standardized annotation fields and can
include `values`, `value_template`, `join`, `_views`, and `_groups` rules. The Synapse Dataset
Manager can generate a scaffold from CSV/XLSX/ADAT metadata; targets and value translations
must be reviewed before applying the mapping during annotation generation.

Examples include:

- `mapping/ASSESS_ALL_ALS_Dataset.dict`
- `mapping/PREVENT_ALL_ALS_Dataset.dict`
- `mapping/ASSESS_Speech.dict` and `mapping/PREVENT_Speech.dict`
- `mapping/ALL_ALS_Biomarker.dict` and `mapping/all_als_nfl.dict`

### Mapping Workflows

The Synapse Dataset Manager has moved to the
[Synapse Dataset Manager repository](https://github.com/amp-als/synapse_dataset_manager).
Use its documented workflows to generate or apply reviewed `.dict` mappings against schemas
built by this repository.

The LinkML model and generated schemas are independent of the mapping format. Whether annotations
are produced by the C-Path JSONata workflow or by a reviewed `.dict` mapping, validate the
resulting output against the appropriate schema under `json-schemas/`.

### Mapping Features

- **Source-specific mappings** using JSONata or reviewed `.dict` files
- **Column and value translation** for tabular and ADAT metadata
- **Schema validation** against generated JSON schemas
- **View and join rules** for file-level annotation generation
- **Error handling and reviewable mapping artifacts**

## Dataset Indexing

The [Synapse Dataset Manager](https://github.com/amp-als/synapse_dataset_manager) uses this
repository's generated JSON Schemas to create schema-aware Synapse Dataset tables and
staging-folder entity views—the queryable indexes for datasets and their files. See
[Dataset indexing with Synapse Dataset Manager](docs/DATASET_INDEXING.md) for the model-to-manager
handoff and links to the manager's operational workflow.

## Development

### Environment Setup

```bash
# Clone the repository
git clone <repository-url>
cd data-model

# Create the environment, or update it and prune removed dependencies.
# Re-run this command to take compatible dependency upgrades.
bash local_setup/setup.sh

# Activate the environment
conda activate amp-als

# Verify tools used by the build are available
which yq bb jq
# The Makefile invokes the repository-local retold binary:
ls retold/retold
```

The environment tracks compatible Synapse client 4.x releases (`synapseclient>=4.15.0,<5`). Version 5 is intentionally excluded until legacy Synapse client APIs in the repository notebooks are migrated.

### Build and Test Commands

```bash
# Build artifacts
make all
make ALS.jsonld
make dist/ALS.yaml
make ALS.ttl
make linkml_jsonld
make Dataset
make ClinicalDataset
make OmicDataset
make BiomarkerDataset
make ClinicalRecordSetFile
make ClinicalFileSetFile
make OmicRecordSetFile
make OmicFileSetFile
make BiomarkerFile
make GEODataset
make GEOFile
make SRADataset
make SRAFile
make SpeechDataset
make SpeechFile
make MetadataSchema
make -B

# Validate schema format
schematic schema convert ALS.jsonld

```

### Mapping Validation

The repository does not currently include a JSONata execution script. The legacy
`mapping/cpath.jsonata` expression requires an external JSONata evaluator and should be
reviewed against the current schema before use.

For dictionary-based workflows, use the [Synapse Dataset Manager](https://github.com/amp-als/synapse_dataset_manager)
to generate or apply mappings, then review its resulting annotations against the appropriate schema.

### Development Workflow

1. **Modify schemas** in `modules/` directory
2. **Update mappings** in `mapping/` for new data sources
3. **Test changes** with `make Dataset` or `make all`
4. **Validate output** with sample data transformations
5. **Update documentation** as needed

### Adding New Data Sources

1. **Add the source to `DataSourceEnum`** in `modules/entities/Subject.yaml`, if it is a
   new provenance prefix.

2. **Choose the mapping format** based on the input and workflow:
   - Use a `.jsonata` expression for structured JSON-to-schema transformations.
   - Use a `.dict` mapping for tabular/ADAT metadata and Synapse Dataset Manager annotation
     workflows. See the [manager repository](https://github.com/amp-als/synapse_dataset_manager)
     for its current commands and review requirements.

3. **Validate the generated output** against the appropriate schema under `json-schemas/`
   and document the new source and mapping workflow in this README and the relevant docs.

### Code Style Guidelines

- **YAML**: 2-space indentation, follow LinkML schema conventions, include description fields
- **Python**: PEP 8, use type hints, handle exceptions with try/except, import JSONata as `from jsonata import jsonata`
- **Mappings**: Use `.jsonata` expressions for structured JSON transformations and reviewed `.dict` files for tabular/ADAT annotation workflows
- **File naming**: snake_case for scripts, PascalCase for YAML classes
- **Imports**: Group standard library, third-party, then local modules with blank lines
- **Documentation**: Update README and inline docs for schema changes

## Repository Hygiene

### Generated and Temporary Files

Generated outputs under `ALS.jsonld`, `dist/`, and `json-schemas/` are tracked build artifacts
and should not be deleted without rebuilding them. Temporary intermediate files that may be
removed include:

- `merged*.yaml`
- `relevant_props.yaml`
- `relevant_enums.yaml`
- `temp.yaml`
- `tmp.json`

To remove only temporary intermediates:

```bash
rm -f merged*.yaml relevant_props.yaml relevant_enums.yaml temp.yaml tmp.json
```

### Local-Only and Sensitive Files

Keep these out of version control and store credentials outside the repo:

- `client_secret.json`
- `schematic_service_account_creds.json`

## Contributing

### Making Changes

1. **Create feature branch** from main
2. **Implement changes** following development guidelines
3. **Test thoroughly** with `make all` and sample data
4. **Update documentation** including this README
5. **Submit pull request** with clear description

### CI/CD

The repository CI currently:
- Builds generated model artifacts
- Runs schema validation with `schematic schema convert ALS.jsonld`

Run the Python tests locally with `pytest tests/`; CI does not currently claim to run the full
pytest suite or an automated breaking-change check.

## Recent Schema Changes

For the chronological change logs, see the monthly reports in [`docs/data-model-changes/`](docs/data-model-changes/), including [`July 2026`](docs/data-model-changes/DATA_MODEL_CHANGES_JULY_2026.md), [`August 2026`](docs/data-model-changes/DATA_MODEL_CHANGES_AUGUST_2026.md), [`September 2026`](docs/data-model-changes/DATA_MODEL_CHANGES_SEPTEMBER_2026.md), [`October 2026`](docs/data-model-changes/DATA_MODEL_CHANGES_OCTOBER_2026.md), [`November 2026`](docs/data-model-changes/DATA_MODEL_CHANGES_NOVEMBER_2026.md), and [`December 2026`](docs/data-model-changes/DATA_MODEL_CHANGES_DECEMBER_2026.md).

### December 2026 — BioSEND Clinical Catalog and File-Schema Updates

See [`docs/data-model-changes/DATA_MODEL_CHANGES_DECEMBER_2026.md`](docs/data-model-changes/DATA_MODEL_CHANGES_DECEMBER_2026.md)
for the complete change summary. Highlights include clinical `vendor` support, aggregate
clinical biospecimen fields, the canonical `BioSEND` and `PBMC` values, and centralized
nested-schema generation.

### July 2026 — GEO/SRA Schema Addition

Added dedicated schemas for datasets/files sourced from the NCBI archives — **GEO**
(Gene Expression Omnibus) and **SRA** (Sequence Read Archive) — as derivatives of the
Omic schemas.

**`modules/geo_sra/` (new folder)** — canonical home for all NCBI archive identifiers:
- `geo.yaml`: slots `GSE`, `GSM` + mixins `GEODatasetMixin` (GSE), `GEOFileMixin` (GSE, GSM)
- `sra.yaml`: slots `SRP`, `SRR`, `SRS`, `SRX`, `BioProject`, `BioSample` plus
  `totalBases`, `totalReads`, `nucleicAcidSource`, `biospecimenSubtype`, `isPostMortem`,
  and `CNSRegion`, grouped through the SRA dataset/file mixins.
- All identifier slots are `multivalued` strings, `in_subset: [portal]`

**`modules/datasets/` (new classes)**
- `SRAFile` (`is_a: OmicFileSetFile`) / `SRADataset` (`is_a: OmicDataset`) — SRA is the base:
  raw reads can be submitted straight to SRA/BioProject with no GEO record.
- `GEOFile` (`is_a: SRAFile`) / `GEODataset` (`is_a: SRADataset`) — **GEO specializes SRA.**
  A sequencing GEO record is always mirrored in SRA, so a GEO entity *is* an SRA entity
  plus GEO accessions (`GSE`/`GSM`). The inverse does not hold, hence the one-way
  inheritance (`GEO → SRA → Omic`). GEO therefore inherits every SRA + Omic field.

**`modules/shared/props.yaml`**
- Promoted the previously dead `readLength` slot to `in_subset: [portal]` + `multivalued: true`
  (range stays `integer`) so `SRAFileMixin` can reference it instead of redefining it.

**`Makefile`**
- New targets `GEODataset`, `GEOFile`, `SRADataset`, `SRAFile` (added to `all`). GEO targets
  additionally merge the SRA source files so the `is_a SRA…` chain resolves. Nested wrappers
  `json-schemas/GEOFileNested.json` and `SRAFileNested.json` support file-level annotation templates.

**Synapse Dataset Manager**
- GEO/SRA schemas are consumed dynamically by the external
  [Synapse Dataset Manager repository](https://github.com/amp-als/synapse_dataset_manager)
  for template generation, type detection, dataset creation, and column reordering.

**`geo` / `sra` in `DataSourceEnum`** (`modules/entities/Subject.yaml`) already existed as
data-source prefixes and are unchanged.

---

### July 2026 — Slot Deduplication & DRY Cleanup

The primary focus of this work was consolidating many shared portal slots in `props.yaml` and reducing duplicate field definitions. Some mixin-local attributes remain inline where they are not shared portal slots.

**`modules/shared/props.yaml`**
- Promoted to the canonical source of truth for all cross-class fields
- Added `in_subset: [portal]` and corrected `multivalued`/`required` for 15 existing slots that were previously dead code (`assay`, `fileFormat`, `libraryLayout`, `libraryPreparationMethod`, `assessmentType`, `clinicalDomain`, `administrationMode`, `studyPhase`, `keyMeasures`, `hasLongitudinalData`, `completenessLevel`, `contributor`, `species`, `citation`, `creator`)
- Added 8 new slots promoted from inline duplicates: `platform`, `keywords`, `curationLevel`, `studyType`, `GEOSuperSeries`, `FACSPopulation`, `participant_count`, `alignmentMethod`
- Fixed `funder` slot: `range: string` → `range: FunderEnum`, added `multivalued: true`
- Fixed `dataType` slot: added `multivalued: true`, `required: false`

**`modules/mixins/` and `modules/base/`**
- Removed all inline `attributes:` definitions for fields that are now canonical slots in `props.yaml`
- `CommonMetadataMixin`: `description`, `creator`, `contributor`, `species`, `citation` → `slots:` references
- `BaseDataset`: `title`, `keywords`, `curationLevel`, `studyType`, `participant_count` → `slots:` references; introduced `slot_usage: keywords: required: true` for dataset-level override
- `BaseFile`: `keywords`, `curationLevel` → `slots:` references
- `OmicDatasetMixin`: `assay`, `libraryLayout`, `libraryPreparationMethod`, `GEOSuperSeries`, `FACSPopulation` → `slots:` references
- `ClinicalDatasetMixin`: `clinicalDomain`, `studyType`, removed dead `dataType: range: Data` definition
- `OmicFileMixin`: `assay`, `libraryLayout`, `libraryPreparationMethod`, `GEOSuperSeries`, `FACSPopulation`, `alignmentMethod` → `slots:` references
- `ClinicalFileMixin`: `clinicalDomain`, `studyPhase` → `slots:` references; corrected `studyPhase` range from `string` to `StudyPhaseEnum`

**`modules/datasets/`**
- `OmicDataset`, `OmicFile`: `platform` → slot; `libraryPreparationMethod` removed from class (now via mixin slot)
- `OmicFile`: `alignmentMethod` removed from class (now via mixin slot); `fileFormat` → slot
- `ClinicalFile`, `SpeechFile`: `fileFormat` → slot; `ClinicalFile` additionally: `assessmentType`, `administrationMode`, `studyPhase`, `keyMeasures`, `hasLongitudinalData`, `completenessLevel`, `studyType`, `participant_count` → slots

**`modules/portal/Dataset.yaml`**
- Added `slots: [dataType]` + `slot_usage: dataType: required: false` so the union schema retains `dataType` without the deprecated `Data` class range

**`Makefile`**
- Removed dead `modules/omics/library-strategy.yaml` reference (file deleted in prior commit)
- Added missing enum files to targets to fix previously unconstrained fields: `file-formats.yaml` to OmicFile/ClinicalFile/File; `parameters.yaml` to OmicDataset/Dataset; `platforms.yaml` to Dataset/File; `assessment-types.yaml` and `ClinicalAssessment.yaml` to File/Dataset

---

### July 2026 — Speech Schema Addition

**`modules/datasets/SpeechDataset.yaml`** (new)
- Covers digital speech assessment datasets sourced from SDTM FT domain records
- Fields: `dataType` (SpeechDataTypeEnum), SDTM-derived aggregates (`assessmentTypes`, `ftTestCodes`, `ftStresuValues`), `vendor`, `collectionLocation`, `sdtmDomain`

**`modules/datasets/SpeechFile.yaml`** (new)
- Covers three entity types: sample folders, session folders, and ZIP archives
- Subject identifiers: `nihguid`, `neurostamps`, `neuroguid`, `subjid`
- SDTM FT fields at sample level: `ftStresu`, `ftGrpId`, `ftRefId`, `ftTstDtl`, `ftDtc`
- SDTM FT fields at session level: `ftTest`, `ftTestCd`, `ftStat`, `ftReasnd`, `ftNam`, `suppLoc`, `sdtmDomain`, `sessionId`
- Enum: `FTMeasurementDetailEnum` (`Aggregate`, `Step`)

**`modules/speech/data-types.yaml`** (new)
- `SpeechDataTypeEnum` with speech-specific data type values

---

### July 2026 — Enum & Attribute Consolidation

See [`docs/data-model-changes/DATA_MODEL_CHANGES_JULY_2026.md`](docs/data-model-changes/DATA_MODEL_CHANGES_JULY_2026.md) §1–12 for full details. Highlights:

- **`CurationLevelEnum`** unified from two divergent definitions into `common-enums.yaml`; core dataset/file curation semantics use `curationLevel` (some biomarker-specific processing metadata remains defined separately)
- **`libraryStrategy` removed** — consolidated into `assay`; `modules/omics/library-strategy.yaml` deleted
- **`funder`** given a controlled vocabulary (`FunderEnum` in `portals.yaml`)
- **`program`** renamed from `collection` / `CollectionEnum` → `ProgramEnum`
- **`repository`** is the canonical repository field, wired to `RepositoryEnum`
- **`dataFormat` removed** — `fileFormat` is the canonical file-format field
- **`CohortTypeEnum`, `CohortEnum`** added to `BaseDataset` for cohort-level metadata
- **`SpeechDataset`/`SpeechFile`** added to Makefile as build targets

---

## Additional Resources

- **LinkML Documentation**: https://linkml.io/
- **JSONata Language**: https://jsonata.org/
- **Schematic Framework**: https://github.com/Sage-Bionetworks/schematic
- **AMP-ALS Portal**: https://www.synapse.org/#!Synapse:syn2580853

For questions or support, please contact the maintainers or create an issue in this repository.
