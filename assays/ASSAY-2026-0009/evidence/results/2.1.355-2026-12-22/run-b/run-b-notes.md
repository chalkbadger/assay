# ASSAY-2026-0009 rerun on Claude Code 2.1.355: run B (independent reproduction)

- Assay commit cloned: chalkbadger/assay main 1bc0cf74b5dd8de1b515c8245c6ba601242fd5c0
- Computer: disposable Blob cloud computer, Ubuntu 24.04.5 LTS x86_64; no Anthropic login or token
- Pin move only (pin-move.diff); setup.sh hash checks passed; `claude --version`: 2.1.355 (Claude Code)
- run.sh: 3 runs + judge, 38m; assay.py exit 1 (6 can't-tell rows: S3-none, S4-none x3), judge.py exit 1, as on 2.1.353
- pytest: 144 passed
- comparison.md: every route, plant, control, route-is-real control and scope row matches the published 2.1.353 verdicts (0 differ); verdicts.md is identical apart from its first line
