# Native Tech Generator baseline and candidate gate

The original [PR #59](https://github.com/wickidcow/SF_Supreme/pull/59) witness found a physical stack identity defect in the published Slimefun Legacy v4.1.83 core: five fresh CARBONADO outputs were assimilated into a distinct synthetic stack of three. The count remained eight, but the fresh output inherited the existing stack's unrelated presentation. Core [PR #687](https://github.com/wickidcow/Slimefun-Legacy/pull/687) corrected this boundary.

The original `SupremeNativeTechProbe.java` and `run_probe.py` remain byte-for-byte unchanged. `native-tech-v83.yml` is now a manual reproduction of that known failing published-release witness. The automatic `native-tech-candidate.yml` replaces its permanently failing PR check with a paired gate; it does not turn a failed baseline into a passing product result.

## Required outcomes

The workflow checks out exact core source `a015e3acdd792053652ec75d3ef7c9be33b24138`, builds its candidate JAR, verifies both embedded source fields and Java 21 bytecode, and records the JAR hash and version. It runs that commit's unmodified core-owned [Supreme producer harness](https://github.com/wickidcow/Slimefun-Legacy/blob/a015e3acdd792053652ec75d3ef7c9be33b24138/docs/native-supreme-producer.md). The local witness must match the harness copy and its original SHA-256. Synthetic receipt-rejection tests run normally and with Python optimization enabled before native execution.

Both Paper 1.21.11/132 (Java 21) and stable Paper 26.3/273 (Java 25) require:

1. The immutable official core v4.1.83 and Supreme 1.0.22 pair must reproduce the exact known three-to-eight assimilation, including the original assertion, slots, quantities and typed native captures. The baseline manifest says `EXPECTED_BASELINE_DEFECT`, never `PASS`. Unrelated failures are rejected; there is no baseline restart claim.
2. The source-bound candidate core with the same unchanged official Supreme JAR and original producer probe must preserve the distinct three and place the fresh five separately. The actual registered generator, paid progress, full-output/no-charge controls, card/template invariants, ten native metadata guards, eight representation controls and normal restart must all pass.
3. The harness must retain loaded code-source/class/remap bindings, independent JVM identities, normal shutdown receipts, exact saved-menu quantities and metadata, and unchanged seed evidence files. The workflow uploads the raw native logs, typed captures, original/remapped plugin JARs and manifest for independent review.

The prior three-runtime published-v83 witness remains manually reproducible, including Paper 26.2/129 and the original 26.3/145 beta input. Those old runs are not relabelled as current stable-runtime or candidate passes. Existing Maven, presentation, preservation and cross-core compatibility checks remain required; the combined candidate compile workflow is pinned to the same current core source.

This batch changes test coordination only. It does not modify Supreme production code, item/recipe IDs, saved inventories, published v83 or Supreme 1.0.22 assets. The automatic native result covers the official Supreme binary on the specified candidate core; it does not certify later Supreme production changes. Authentic historical AlbionMC stock, connected-client cheat actions, other producers, crash recovery and Folia remain outside this fixture's claim.
