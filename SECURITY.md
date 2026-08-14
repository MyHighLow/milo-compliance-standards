# Security policy

## Reporting a vulnerability

Report vulnerabilities privately by opening a draft security advisory under the
repository's **Security → Advisories** tab, or by email to
`milosulipeck@gmail.com`.

Please do not open a public issue for a security problem — a public issue
discloses the problem to everyone at the moment it reaches the maintainer.

Expect an acknowledgement within a week.

## Scope

This repository contains compliance rules as markdown, and a stdlib-only script
that validates their format. There is no service to attack and no data to
exfiltrate, but two things here are worth reporting:

- **A parser or CI weakness** — anything in `tests/` or
  `.github/workflows/` that could be made to execute attacker-controlled content
  from a pull request.
- **A rule that produces unsafe guidance** — a rule whose "How to check"
  instructs an automated auditor to do something harmful, or whose wording can
  be exploited to suppress a finding.

The second matters more than it sounds. These rules are read by an automated
system that also reads untrusted repository content. A rule written so that a
repository can argue its way out of a verdict is a real weakness in the
standard, and it is in scope.

## Supported versions

`main` only. Rules are fetched from the default branch at audit time, so there
are no released versions to support.
