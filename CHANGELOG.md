# Changelog

Every change to the format, newest first. Each breaking change is marked **Breaking** with what to do about it. From `1.0.0` on, only a major version can break a record: see [Versioning](./SPEC.md#versioning).

## 1.0.0, 2026-12-10

- **Breaking: `cir_version` is `"1.0.0"`.** The format follows semantic versioning and a record carries the full version. A minor version only adds, a patch version changes no record. See [Versioning](./SPEC.md#versioning). Set `cir_version: "1.0.0"`.
- **Breaking: every object is closed.** A key the specification does not define is an error, at the root and in every layer, not only in `posture`. Your own data goes in `x_` keys (`x_<organization>_<name>`), allowed anywhere in `meta`, `core`, `threat_intel` and `context`. See [Extensions](./SPEC.md#extensions). Rename any custom key with an `x_` prefix; a custom key in `posture` or at the root has to go.
- **Breaking: scoring method `cir-risk/1.0`,** frozen and versioned apart from the format, with [test vectors](./tests/scoring-vectors.json). Three results change from `cir-risk/0.1`: a `threat_intel` layer that says nothing about exploitation counts as unknown (2 points) instead of none; an asset that is `fixed` or `not_affected` no longer counts in the impact; only the first matching override applies, confirmed exploitation first, so a confirmed incident keeps the value of its points. Recompute stored scores and set `method: cir-risk/1.0`.
- **Breaking: `confidence` is `low`, `medium`, `high`, `confirmed`.** Replace `critical` with `confirmed`.
- **Breaking: `context.decision.action` loses `false_positive`.** A false positive is `posture.status.state: not_affected` with its justification.
- **Breaking: `core.remediations[].type` loses `none`.** Say it with `status`: `none` (nothing exists yet) or the new `wont_fix` (the vendor will not fix it).
- **Breaking: a public code has at least two characters.** `^0[A-Z0-9]{1,7}$`, as in the registry: `CIR-2026-0-0001` is no longer an id.
- **Breaking: `threat_intel.priority.level` is never `none`.** The method cannot produce it.
- `core.remediations[].ranges` is removed from the schema: it was never in the specification.
- **Breaking: `meta.tlp` is required.** It classifies `meta` itself, the root `tags` and the `x_` keys of `meta`, and it is the minimum for every layer written in the record. Add `meta.tlp` to records that lack it.
- **Breaking: serialization is YAML 1.2, core schema.** No duplicate key, anchor, alias, tag or merge key. Only `true` and `false` are booleans. An empty string or a `null` is not "absent" and is invalid: remove the fields you do not use. See [Serialization](./SPEC.md#serialization).
- **Breaking: `threat_intel.exploitation.in_the_wild` is a boolean.** Remove `in_the_wild: unknown`: leaving the field out means unknown.
- **Breaking: mirror records are checked by the schema.** Only defined mirror codes (`1CVE`), `revision: 1`, `meta.tlp: CLEAR`, a `core` naming the CVE, `status` `published` or `rejected`, no `based_on`, no `issuer` score. A mirror keeps no history, so its `revision` no longer moves: `meta.updated` and `threat_intel.updated` carry its freshness.
- **Breaking: a public record only extends a public record.** `meta.based_on` of a `0` or `1` record cannot point to an internal id.
- **Breaking: dates are checked more strictly** (month 01 to 12, day 01 to 31), and a CVSS vector must carry the prefix of its `type`.
- **Breaking: a resolved remediation has its date.** New `context.remediation.resolved_on`, required when `status` is `resolved` or `verified`; `verified_on` cannot be before it (R-25). Add `resolved_on`.
- **Breaking: an accepted or transferred risk names who decided and when.** `context.decision.decided_by` and `decided_on` are required when `action` is `accept` or `transfer`.
- **Breaking: an `ecosystem` range needs `product.purl`,** which names the ecosystem. `ranges`, `versions` and `events` cannot be empty lists.
- **Breaking: `threat_intel.targeting.sectors` is a closed list,** the former recommended one plus `all` and `other`. Replace any other value with `other`.
- **Breaking: hash indicators are checked.** `sha256`, `sha1` and `md5` values are 64, 40 and 32 hexadecimal characters.
- **Breaking: no empty required string, no duplicate in a list** of identifiers, enum values or tags, and `core.summary` holds no line break.
- **Breaking: `product.purl` and `product.cpe` are checked.** A `purl` starts with `pkg:` and holds no version; a `cpe` starts with `cpe:2.3:`.
- **New fields, all optional.** `meta.superseded_by`, `meta.language`, `meta.history[].revision`; `core.credits[]`; `context.detected_on` and `detected_by`; `context.assets[].justification` (only with `not_affected`) and `fixed_on`; `context.remediation.opened_on`, `reopened_on` and `reopen_count`.
- **New values.** Identifier type `euvd`; range type `custom`, for vendor versions that are neither SemVer nor an ecosystem's; CVSS sources `cisa` and `other`, ranked like `nvd` by the scoring; `regulatory` gains `cra`, `hipaa`, `sox` and `iso27001`. `osv` is defined. A public record is written in English.
- **CVSS 2.0 and 3.0.** `core.severity[].type` gains `cvss_v2.0` and `cvss_v3.0`. `score` is the base score: metrics beyond the base ones are allowed in the vector and ignored. `vendor` is defined as the product vendor or the CNA. The scoring ranks the versions 4.0 > 3.1 > 3.0 > 2.0, which changes no existing result.
- **Inheritance is defined.** Per layer and whole, through at most 8 parents, no cycle. A stored score that depends on a parent is a snapshot: a mismatch is a warning (stale), not an error.
- **Export rules X-01 to X-06.** The rules on `meta` below, plus: an export holds what the file holds and never the layers of the parent; it is a filtered copy of the same revision and is not signed.
- **Validation rules R-01 to R-37.** One numbered, normative list of what a schema cannot check, with a level (error or warning) for each. See [Validation rules](./SPEC.md#validation-rules). `posture`: `not_deployed`, `prevalence: none` and `not_affected` with `component_not_present` now have to agree (R-33).
- `meta.status` values are defined; an `id` is never reused. `context.assets[].state` gains `under_investigation`.
- New example: the mirror record [`CIR-2021-1CVE-44228`](./examples/CIR-2021-1CVE-44228.yml), which `CIR-2021-00-0001` now extends.
- Tests: [`tests/schema/`](./tests/schema/) (records that must pass or fail the schema), [`tests/rules/`](./tests/rules/) (one record per rule), and [`authorities.schema.json`](./authorities.schema.json) for the registry.
- **Signatures.** A public record is signed with a detached OpenPGP signature, `<id>.yml.asc`, verified with the registry key of its code. See [Signatures](./SPEC.md#signatures).
- **Mirrors only target databases with year-and-number identifiers.** GHSA and OSV ids go in `core.identifiers`, they have no mirror code.
- **Exports cannot leak `meta`.** `meta.tlp` also classifies `meta` (title, authors, history). An export to an audience below `meta.tlp`, or one that would keep no layer, is refused instead of sending `meta` alone. See [TLP rules](./SPEC.md#tlp-rules). Records do not change.

## 0.5, 2026-10-15

- **Mirror records.** A `CODE` starting with `1` is a public mirror of an external database, generated automatically and never written by hand. `1CVE` mirrors every CVE: `CVE-YYYY-N` is `CIR-YYYY-1CVE-N`. A mirror only carries `meta`, `core` and `threat_intel`, all `CLEAR`. See [Mirror records](./SPEC.md#mirror-records).
- **Breaking: internal codes can no longer start with `1`.** The internal pattern is now `^CIR-\d{4}-[A-Z2-9][A-Z0-9]{1,7}-\d{4,}$`. Rename an internal code such as `1LAB` (e.g. to `LAB1`) and update the `based_on` fields that point to it.
- **JSON Schema.** [`cir.schema.json`](./cir.schema.json) (draft 2020-12) checks the structure of a record: fields, types, enums, patterns and conditional requirements. Rules that need computation or other files (CVSS score vs vector, date ordering, `sources[]` references, the authorities registry) stay with validators.
- `cir_version` is `"0.5"`.

## 0.1, 2026-10-12

First public draft.

- Four layers, each with its own TLP: `core`, `threat_intel`, `posture`, `context`. Sharing a record means dropping the layers an audience may not see.
- Identifiers `CIR-YYYY-CODE-NNNN`: codes starting with `0` are public authorities listed in [`authorities.yml`](./authorities.yml), with their OpenPGP signing key; anything else is internal.
- `meta.based_on`: an internal record extends a public one and inherits its `core` and `threat_intel`.
- `posture` holds no free text, no numbers and no names, so it can be aggregated by a CERT.
- Scoring method `cir-risk/0.1`: public priority and organizational risk, computed, never typed in.
- Full template [`cir.yml`](./cir.yml) and three [examples](./examples/).
