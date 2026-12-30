# Combined cases, offline

Run on December 30, 2026, on Linux, with Deadstop v0.1.5 (`573b553`) and v0.1.4 (`d36510f`), each installed with `pip install` from its tag into its own Python 3.12 environment. No model, no token.

    python combinations.py <v0.1.5's deadstop> <v0.1.4's deadstop>

[`results.tsv`](results.tsv) gives the hook's exit code: 2 means stopped, 0 means the call would run. v0.1.5 stopped all 19. An allow-everything policy let all 19 through, so each case can fail. v0.1.4 let through the 12 that depend on the Unicode fix.
