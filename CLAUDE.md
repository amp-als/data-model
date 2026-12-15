# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Data model changes — REQUIRED reading

**Whenever you add, edit, or remove any attribute, enum, slot, class, or mixin in the
LinkML data model (`modules/**`), you MUST read and follow
[`docs/DATA_MODELING_RULES.md`](docs/DATA_MODELING_RULES.md) — every time, without
exception.**

Non-negotiable highlights (the full rules live in that doc):

- **Define everything exactly once.** Search before adding (`grep -rn "Name" modules/`);
  reference existing definitions instead of duplicating them.
- The source of truth is `modules/**`. **Never hand-edit** generated files under
  `json-schemas/`, `dist/`, or `ALS.jsonld`.
- Dataset-level and file-level fields for the same concept **share one canonical enum**.
- The per-schema `Makefile` targets use **hand-picked file lists**, not globs — when you
  add a new enum/slot file, add it to every relevant target or the field is silently
  emitted unconstrained.
- **Always rebuild and verify** after a change (see §8 of the rules doc).

## Synapse Dataset Manager

The Synapse Dataset Manager is maintained in the
[`amp-als/synapse_dataset_manager`](https://github.com/amp-als/synapse_dataset_manager)
repository. Do not add manager code or manager-specific operational documentation here.
This repository supplies the LinkML model and generated JSON Schemas that the manager consumes.

## Annotation verification

For annotation-generation work, **do not verify mappings, counts, or annotation values against local source files** (including `mapping_source/`). Local checks do not prove what the create pipeline generated or uploaded. Verify only from the create pipeline's generated annotation output and, when applicable, the resulting Synapse annotations.

## Build environment

All data-model build commands run through the `amp-als` env:

```bash
mamba run -n amp-als make <Target>     # e.g. OmicDataset, ClinicalFile, all
```

## More repo guidance

See [`docs/AGENTS.md`](docs/AGENTS.md) for project structure, build/test commands, and
commit/PR conventions.
