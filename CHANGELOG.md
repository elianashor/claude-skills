# Changelog

All notable changes are recorded here. Versions follow [Semantic Versioning](https://semver.org).

## [1.1.0] - 2026-12-03

### Added
- `exam-prep` plugin and skill: a blind-tested exam-prediction algorithm (calibration protocol, judge rubric, leak audit, stop rule, held-out check), a question-bank contract for multiple choice, rubric-graded short answer and multi-part quantitative items, verification gates, a teaching and remediation loop, and a failure catalog from the first build.
- Practice app template with Practice, Learn, Progress and Diagnostic tabs. It covers Claude and self grading against rubrics, a confidence on/off switch with a shaky set, and right-click and long-press cross-out. It also covers Learn lessons for every first-try miss with spaced isomorph retests, comments to Claude with replies shown in the app, and a version footer. Progress syncs across devices and survives updates.
- `pincite exam check` and `pincite exam build`: bank validation (schema, rubric sums, answer-length cues, letter balance, isomorph groups, Learn grids, Bayes answers of tree drills) and the app build, which refuses a failing bank.
- `pincite examtest`: a Playwright smoke test of the built app at desktop and phone size with the artifact runtime stubbed.
- Synthetic exam-prep example and tests.

### Fixed
- `pincite guard` no longer reads font-axis ranges in URLs (such as `wght@12..96`) as email addresses: an address now needs a letter top-level domain.

## [1.0.0] - 2026-11-09

First packaged release.

### Added
- Claude Code plugin marketplace with two plugins: `citation-table` and `cheat-sheets`.
- `pincite` Python toolkit and CLI (`footnotes`, `build`, `sweep`, `qc`, `units`, `check`, `guard`, `lint`).
- `pincite build`: one schema-driven builder for supporting, audit, opposing and adverse workbooks, with a strict row-JSON contract and reload verification. Replaces the legacy Mode A-only table script.
- `pincite check`: pin-cite verification against DOCX (rebuilt Word auto-numbering, attached block quotes, footnotes), PDF and text sources; scanning of rendered sheets and tables; wrong-pin vs. phantom diagnosis; negative control.
- `pincite qc` is now schema-aware across all modes and adds unread-but-rated, process-residue, relevance-scale, venue-inflation and unearned-claim checks.
- `pincite guard`: confidentiality guard with a secret denylist, built-in legal-leak patterns, full-history scanning and masked CI output. Usable as a pre-commit hook in any repository.
- `pincite lint`: SKILL.md, plugin manifest, marketplace and vendored-script checks.
- CI on Linux, macOS and Windows across Python 3.10 to 3.13; release workflow with reproducible skill bundles, checksums and an opt-in PyPI trusted-publishing job.
- Synthetic examples and a test suite covering every command.

### Fixed
- Footnote extraction no longer fuses the last word of a wrapped or page-straddling footnote to the next line's first word.
- Running-header detection now identifies the header by page position, so repeated body text is never deleted as a header.

### Security
- All case-identifying material (parties, experts, file names, source titles, figures) removed from the published skills.
