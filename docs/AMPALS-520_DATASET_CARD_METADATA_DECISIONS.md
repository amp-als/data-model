# AMPALS-520 Dataset Card Metadata Decisions

## Purpose

Record decisions for preparing DatasetCollection `syn66496326` metadata for portal dataset cards. These decisions apply to the live Synapse dataset entities and the portal search index `syn75169900`.

## Decisions

### Built-in entity `description` is canonical

Use Synapse's built-in entity `description` for dataset-card text. The Dataset Manager's description input must populate that property; do not retain a duplicate `description` annotation after a successful write. The portal search index must be refreshed and verified against the entity property.

### Provenance and access fields have distinct meanings

- `program`: consortium or initiative that coordinates, generates, or maintains the dataset; it is not a funder.
- `collection`: named grouping of related datasets based on a shared program or source collection.
- `source`: immediate provider or platform from which AMP ALS acquired the dataset.
- `repository`: system or platform where data are available or were deposited.
- `hosting`: current physical/access arrangement for portal users.

### Approved provenance values for this cleanup

The following values were applied to the live DatasetCollection and verified on 18 December 2026. Blank `program` and `collection` values remain blank where the evidence did not support assigning either value.

| Dataset(s) | Applied value(s) | Rationale |
| --- | --- | --- |
| `syn67729513`, `syn67733559`, `syn67737779` | `program` and `collection`: `New York Genome Center ALS Consortium` | The GEO/PubMed records identify the shared NYGC ALS Consortium. |
| `syn72379204`, `syn72379205`, `syn72379206`, `syn72379207`, `syn72379208`, `syn77897838`, `syn77897858`, `syn77897869` | `program`: `AMP ALS`; `collection`: `Critical Path Institute Collection` | C-Path collection portfolio. Retain Critical Path Institute for `source` and `repository`, and `external-access` for `hosting`. |
| `syn76965568`, `syn76965569`, `syn78805407`, `syn78805596`, `syn78845021` | `collection`: `ALL ALS` | ALL ALS dataset family. Retain `program`, `source`, and `repository` as ALL ALS. |
| `syn74568482` | `program`: `AMP ALS`; `repository`: `Synapse`, `Target ALS Data Engine`, `Answer ALS Neuromine Data Portal` | AMP ALS Olink data are available through these repositories. Retain `source`: `AMP ALS` and `hosting`: `mixed`. |
| `syn73686173` | `program` and `collection`: `ALS Compute`; `repository`: `Synapse`, `NHGRI AnVIL`, `dbGaP` | ALS Compute uses Terra as a compute environment, not as the repository. Retain `source`: `ALS Compute`, `hosting`: `mixed`, and the ALS Compute URL. |
| `syn74483113` | `source`: `dbGaP`; no `program` or `collection` | The dbGaP accession `phs004288.v1.p1` supports dbGaP as the immediate source and repository, but not the removed `NINDS_ALS_Omics` qualifier. |
| `syn68932658` | No `program` or `collection` | SRA/BioProject evidence supports the existing SRA source/repository and Synapse hosting, but not a program or collection. |
| Other GEO datasets | No `program` or `collection` | Retain Gene Expression Omnibus as source/repository and Synapse as hosting unless additional evidence is found. |

### Contributor uses the primary attribution

Use the primary contributing organization or the first author as `contributor`. Keep the full person-level contributor list in the dataset wiki rather than duplicating it in the annotation.

### Assay is optional

Leave `assay` blank when a dataset is a clinical, survey, speech, or mixed collection without one authoritative data-generating assay. Use it as an optional card label; use `dataType` and `dataCategory` to describe datasets without an assay.

### Portal Contributors table requires a separate inclusion policy

`syn68804819` (Portal - Contributors) supplies the contributor-image section of the portal; it is not a complete registry of every dataset-level `contributor` value. Define an explicit inclusion policy before adding rows, including whether to include organizations, programs, individual investigators, and entries without a logo or website. Do not automatically add table rows solely because a contributor appears on a dataset.

### Entity `name` is the canonical display title

Use the Synapse entity `name` as the human-facing dataset title. It is required by Synapse, is populated for every dataset in the collection, and is already selected by the portal search index.

### Keep `title` synchronized with entity `name`

`title` remains in the current LinkML Dataset schema for compatibility. For every collection dataset, its annotation value must exactly equal the Synapse entity `name`.

The AMPALS-520 cleanup backfills missing `title` annotations and corrects divergent values. The dataset creation/update pipeline should preserve this invariant going forward.

### Defer `title` deprecation

Do not remove `title` from the data model now. Before proposing deprecation, identify every downstream consumer of the Dataset schema and dataset `title` annotation, confirm it can use entity `name`, and plan any necessary migration. This is a future model decision, not part of the card implementation.

## Card field contract

- **Title:** Synapse entity `name`.
- **Subtitle:** `repository`, which is populated for every collection dataset and identifies the platform where data are available or were deposited. `source` remains legacy metadata and is not used on cards.
- **Description:** built-in Synapse entity `description`.
- **Labels:** prioritize broad `dataCategory`, then one or more informative `dataType` values; show `assay`, `program`, and `collection` when populated and useful. Use selected `keywords` only as a fallback. `species` is not a default card label because the current collection is uniformly human.
- **Access:** render `hosting`/access status separately from labels.

## Consequences for card work

- Do not add annotation `title` to `syn75169900`; it already indexes entity `name`.
- Add `program` and `dataCategory` to `syn75169900` before the full index refresh so the card contract is available to the portal.

## Verification

After the title synchronization, verify directly from Synapse that every member of `syn66496326` has exactly one non-empty `title` annotation equal to its entity `name`.
