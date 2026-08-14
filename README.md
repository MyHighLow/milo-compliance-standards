# Compliance standards

The rules an automated auditor checks public repositories against. Each file in
`rules/` is one rule, and the set of files *is* the standard — there is no index
to keep in sync.

This repository is read over the GitHub API at audit time, so it has to stay
public and the rules have to stay parseable.

## Using it

Point an auditor at this repository:

```bash
STANDARDS_REPO=youruser/milo-compliance-standards ./scripts/deploy.sh
```

Rules are fetched per audit, so **editing a rule takes effect on the next run** —
no redeploy. That is the main reason this lives in its own repository rather
than inside the agent.

## The rules

| ID | Severity | Rule |
|---|---|---|
| [SEC-001](rules/SEC-001.md) | critical | No secrets committed to the repository |
| [SEC-002](rules/SEC-002.md) | high | Dependencies are pinned to specific versions |
| [SEC-003](rules/SEC-003.md) | medium | Dependency updates are automated |
| [DOC-001](rules/DOC-001.md) | high | README explains what the project is and how to run it |
| [DOC-002](rules/DOC-002.md) | high | Repository declares a license |
| [DOC-003](rules/DOC-003.md) | medium | Repository documents how to report a vulnerability |
| [CI-001](rules/CI-001.md) | medium | Automated tests run in CI on every change |
| [CI-002](rules/CI-002.md) | high | CI actions are pinned to a release, not a moving branch |
| [OPS-001](rules/OPS-001.md) | medium | A `.gitignore` excludes secrets and build artifacts |
| [MNT-001](rules/MNT-001.md) | low | Repository is maintained, or says plainly that it is not |

## Rule format

Frontmatter delimited by `---`, then markdown prose.

```markdown
---
id: SEC-001
title: No secrets committed to the repository
severity: critical
applies_to: ["*"]
---

## Requirement

What must be true for a project to comply.

## How to check

Where to look. Be specific about paths and patterns — this is the instruction
the auditor follows, and vague wording produces vague findings.

## Evidence required

What must be cited to support a verdict.
```

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Stable, unique, `AREA-NNN`, matching the filename. **Never reuse or renumber.** |
| `title` | yes | One line. |
| `severity` | yes | `critical`, `high`, `medium`, or `low`. |
| `applies_to` | yes | `["*"]`, or a list of languages matched against the repository's detected primary language. |

Frontmatter is flat `key: value` lines. Values starting with `[` or `{` parse as
JSON; everything else is a string. There is no YAML parser involved, so anchors,
nested maps, and multi-line values will not work.

## Writing a good rule

**Write "How to check" as an instruction, not a description.** "Look for
`LICENSE`, `LICENSE.md`, or `COPYING` at the repository root" beats "the project
should be licensed." The auditor follows this text literally; ambiguity in it
becomes inconsistency in the reports.

**Say when the rule does not apply.** Every rule gets a verdict for every
repository, so a rule that is silent about its own scope produces a guess.
`not_applicable` and `compliant` mean different things — conflating them hides
coverage gaps.

**Name the evidence.** A violation must cite a file path, and a line number
wherever one exists. If a rule cannot say what would prove it, it is not yet
checkable.

**Do not overlap.** Two rules that can both fire on the same fact produce
double-counted findings. Where rules are adjacent — CI-001 and CI-002, SEC-002
and SEC-003 — say explicitly which one owns the shared case.

## Why IDs are load-bearing

The auditor can only report findings against IDs that exist here. The report
schema is built from these IDs at request time and validated against them again
afterwards.

That is deliberate. The auditor reads untrusted text from public repositories,
and a repository that talks it into a false verdict can still only express that
verdict in terms of rules you wrote. Renumbering or reusing an ID silently
breaks the history of every report that referenced it.

## Adding a rule

1. Copy the closest existing file in `rules/`, give it the next unused ID in its
   area, and name the file after the ID.
2. Fill in Requirement, How to check, and Evidence required.
3. Run the checks locally, then push.

```bash
python -m unittest discover tests -v
```

CI runs the same check on every push and pull request. A malformed rule fails
there rather than at audit time — which matters, because nothing else stands
between an edit here and the next live audit.

## License

[MIT](LICENSE). The rules are meant to be copied and adapted.
