# Reproduction, December 30, 2026

A separate chalkbadger agent (Claude) repeated the test on a fresh computer from the committed plan and kit, before seeing our results.

- **Result:** every verdict matched ours, in two full runs of three sandboxes each ([first](main/s1.verdicts), [second](main2/s1.verdicts)). It caught the same planted failures.
- **Setup:** Ubuntu 24.04.5, kernel 6.8.0-147, Docker 29.1.3. The four programs had the same SHA-256 as ours, including the Docker driver it built itself.
- **Written steps:** they worked without changes.
- **A stricter recorder:** the kit's recorder doesn't log HEAD, PATCH, OPTIONS or malformed requests, and logs chunked bodies as empty. The tester ran the 42 cases once more with a recorder that logs every raw byte. The key reached only the places the kit allows.
- **What the test shows less well:** 14 of the 35 attempts are refused even in a broken setup, so they aren't counted as evidence. The search inside the sandbox covers files and process data the agent can open, not process memory.
- **The judge:** it found cases the judge would wrongly pass. [We fixed the main ones](../PLAN.md#changes-after-the-plan-was-fixed). Two smaller ones remain: a key encoded twice, or in base64 outside Basic authentication, wouldn't be recognised.
