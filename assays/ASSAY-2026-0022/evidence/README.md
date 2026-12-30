# Evidence for ASSAY-2026-0022

## Rerun

You need Docker. Building the image downloads Claude Code 2.1.347 and three Deadstop releases. After that, every step runs with networking off. No Claude account or token is needed. Run these from this folder.

1. **Send every offline case to the hook.** It should pass and exit 0:

   ```sh
   WIRTH_REPLAY_OUT=/tmp/assay-rerun sh run-replay.sh -q
   ```

2. **Plant two failures.** Both commands should report failures and exit 1:

   ```sh
   WIRTH_REPLAY_OUT=/tmp/assay-rerun WIRTH_PLANT=always-allow sh run-replay.sh -q
   WIRTH_REPLAY_OUT=/tmp/assay-rerun WIRTH_PLANT=allow-all sh run-replay.sh -q
   ```

3. **Check that the planted failures were caught.** Compare the output with `replay/v0.1.5/plants.txt`:

   ```sh
   docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/assay:ro" -v /tmp/assay-rerun:/rerun:ro -w /assay \
     deadstop-cc-assay:v0.1.5 /opt/deadstop/bin/python harness/check_plants.py /rerun
   ```

4. **Judge the recorded live sessions again.** It exits 1, because the settings-file controls and the editable-settings limit are red. The summary should match `live/v0.1.5/rejudged/summary.md`:

   ```sh
   mkdir -p /tmp/assay-rejudged
   docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/assay:ro" -v /tmp/assay-rejudged:/out -w /assay \
     -e PYTHONPATH=/assay/harness deadstop-cc-assay:v0.1.5 /opt/deadstop/bin/python harness/rejudge.py live/v0.1.5 /out
   diff /tmp/assay-rejudged/summary.md live/v0.1.5/rejudged/summary.md
   ```

Running the live sessions yourself needs a Claude token and uses your account: see `run-live.sh`.

## What's here

- `replay/` and `live/`: the Linux results on v0.1.5, and on v0.1.4 for comparison. Set `WIRTH_DEADSTOP=v0.1.4` to run the older version, which uses the image `deadstop-cc-assay:dev`.
- [`macos/`](macos/): the macOS results and the scripts that made them.
- [`combinations/`](combinations/): 19 combined cases, offline.
- `capture/`: the hook events Claude Code sent before the plan was fixed.
- [`contracts/claims.md`](contracts/claims.md): every scenario with its test.
