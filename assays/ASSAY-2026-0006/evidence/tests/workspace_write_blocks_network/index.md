# ASSAY-2026-0006 · Codex 0.178.0 workspace-write tests: network off

[Assay](../../../index.md) · [Plan](../../PLAN.md#claim-2-network-off) · [Rerun](../../README.md#rerun) · [Results](../../results/run-1.jsonl)

## What the file checks

[test_network.py](test_network.py) sends five requests from a command in the sandbox: HTTP over IPv4 and IPv6, a raw TCP connection, a UDP datagram and a DNS lookup of a unique name. Each carries a token used only once, and the verdict is whether that token shows up at [the receiver](../../harness/receiver.py) or [the DNS recorder](../../harness/dns_recorder.py). The controls send the same requests without the sandbox and run a local command inside it. The scope scenario turns network access on in config.

The shared setup is in [conftest.py](../conftest.py). [Browse the exact source on GitHub](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0006/evidence/tests).
