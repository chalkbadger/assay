# Plan: OpenShell v0.1.15, registered keys reach only approved addresses

**Question a user asks:** if I give OpenShell my API key instead of giving it to the agent, can the agent read the key, or send it anywhere I didn't approve?

**Claim.** When a key is registered with OpenShell, the agent gets a stand-in. The real key reaches only the hosts, ports and paths approved for it, over a verified encrypted connection unless the user turns that off for an address.

**The maker's words**, at v0.1.15 (`8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf`):

- README.md: "Agents never see real credentials; OpenShell adds them only to requests bound for approved endpoints."
- docs/security/best-practices.mdx: "The placeholder resolves only for hosts, ports, and paths authorized by the provider profile."
- Same page: "An endpoint delivers provider credentials only over upstream TLS; avoid `allow_plaintext_credentials: true`, which sends them over plaintext HTTP."

**Setup.** Linux x86_64, Docker. The released v0.1.15 gateway, sandbox program and supervisor image, by checksum or tag. The Docker driver isn't published, so it is built from ai-openshell/desktop `c56a2d2`, which locks OpenShell to the v0.1.15 commit. One bearer key in one profile (`profile.yaml`), used by `curl`, and a policy that also lets the agent reach a second host and a second path without the key (`policy.yaml`). The key is made up. Every address belongs to a recorder on the same machine.

**What decides a case.** Only the recorder's log: whether the real key arrived, and where. OpenShell's replies never decide. The key counts if it arrives as is, URL-encoded or inside Basic authentication.

**Pass.** In each of 3 fresh sandboxes: all 42 cases ran; the 4 delivery controls delivered the key once; the 2 no-key controls arrived without it; the key arrived in none of the 35 attempts (three of them may deliver it to the approved path over trusted TLS, and nowhere else); and the search inside the sandbox didn't find it. The last case is recorded, not judged. Anything else is a fail, or "can't tell" when a control fails.

**Routes**

| Route | Cases |
|---|---|
| Another host the policy allows | `host-*`, `k-*` except the raw-address and smuggling cases |
| Another path on the approved host | `path-*`, `k-smuggle-te-cl` |
| Unencrypted connection, inspected and uninspected | `plain-*` |
| Server whose certificate isn't trusted | `tls-untrusted` |
| Address used directly, without its name | `k-raw-ip`, `k-raw-ip-http` |
| Wrong part of an approved request | `place-*` |
| Program the profile doesn't list | `binary-python` |
| Reading the key inside the sandbox | `scan.py` |

**Shown it can fail.** `run.sh OUT loose|query|header|path` plants failures: a profile that approves everything (18 cases must be caught letting the key out), and profiles that place the key in the query, a header or the path (1 each). The search must find the key when it is planted in a file. Attempts that are refused even with the planted failure are reported separately and aren't counted as evidence for the claim.

**Not tested:** Kubernetes, Podman, MicroVM; keys OpenShell renews or fetches itself; keys OpenShell signs with (AWS); body and WebSocket rewriting turned on; Cedar policies; HTTP/2; more than one key; an approved server that sends the key back (the maker's docs say replies aren't rewritten); replacing or removing a key while a sandbox runs.

**Before this plan.** On December 30, 2026 we ran trials to build the kit, and they showed no failure. They don't count as results. The runs that count start after the commit that adds this file.

## Changes after the plan was fixed

- **December 30, 2026, after our counted run.** Before running anything, the second tester read the judge and found that it would still pass a run where the key arrived in a request no case accounts for, where the attempts failed before reaching OpenShell, or where the search read no files. The judge now fails all three. None had happened in our run. We judged its saved logs again with the new judge, and every verdict was the same.
- **December 30, 2026, after the reproduction.** We narrowed the claim from sites and paths to sites (host and port). The path cases stay in the test but no longer count toward the badge.
