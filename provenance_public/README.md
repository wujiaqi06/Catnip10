# Public provenance

`participant_commitments.tsv` binds anonymous participant IDs to SHA-256 digests without distributing private material. The existing combined master archive preserves the complete cleanroom provenance. The CAT-PUB003 participant-specific sealed archives independently retain each participant's identity, audited source state, commands, adapter material, patches and required raw logs. They permit future selective disclosure of one identity/provenance chain while the other remains sealed.

`release_manifest.tsv` inventories public repository files and their SHA-256 digests. The manifest excludes itself to avoid recursive hashing.
