"""BioSEND ALL ALS catalog version-update policy.

This policy is intentionally narrow: every staged source must be mapped through
an identity manifest to an existing Dataset member. It reuses the conservative
general workflow's exact-ID matching and never proposes a new file addition.
"""

from . import general

# The CLI uses this to apply the general workflow's optional dictionary/group
# handling without treating this policy as the generic default.
USES_GENERAL_IDENTITY = True
# Catalog releases are already represented by reviewed file-annotation artifacts;
# never inherit ASSESS/PREVENT form dictionaries or mappings from their Dataset config.
SKIP_DATA_DICTIONARY = True
SKIP_DATASET_ANNOTATIONS = True
MATCHED_TARGETS_ONLY = True


def prepare(syn, staging, directory, options, services):
    """Require explicit source-to-canonical-target identity mappings."""
    if not options.get('related_dataset_ids'):
        raise ValueError('biosend_all_als requires configured related_dataset_ids')
    if not options.get('identity_manifest'):
        raise ValueError(
            'biosend_all_als requires --identity-manifest with source_synapse_id '
            'and target_synapse_id for every staged file'
        )
    if options.get('name_column'):
        raise ValueError('biosend_all_als does not support --name-column; use explicit identity mappings')

    names, paths, groups, targets = general.prepare(
        syn, staging, directory, options, services,
    )
    missing = sorted(set(staging) - set(targets))
    if missing:
        raise ValueError(
            'biosend_all_als requires target_synapse_id for every staged file: '
            + ', '.join(missing)
        )
    canonical_target = options.get('canonical_catalog_entity_id')
    if canonical_target and set(targets.values()) != {canonical_target}:
        raise ValueError(
            'biosend_all_als sources must target configured canonical_catalog_entity_id '
            + str(canonical_target)
        )
    return names, paths, groups, targets


def match(existing, staging, names, groups, targets, services):
    """Match only explicitly mapped sources and reject additions."""
    matches = general.match(existing, staging, names, groups, targets, services)
    unmatched = sorted(set(staging) - set(matches.values()))
    if unmatched:
        raise ValueError(
            'biosend_all_als sources must target existing Dataset members; '
            'unmatched sources: ' + ', '.join(unmatched)
        )
    return matches
