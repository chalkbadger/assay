# OpenShell v0.1.15: registered keys reach only approved sites

**Claim family:** [Registered keys reach only approved sites](../../CHALKBOARD.md#registered-keys-reach-only-approved-sites)

**Register an API key with OpenShell v0.1.15, and your agent gets a stand-in instead of the key. The real key reached the site we approved for it. It didn't reach another site or an unapproved unencrypted connection, and the agent couldn't find it inside its sandbox.**

**What this badge covers:** a key you register with OpenShell and approve for certain sites, for an agent in an OpenShell sandbox on Docker.

**What it doesn't cover:**

- **Keys you hand to the agent yourself.** A key in the agent's files or settings is one the agent can read. Register it with OpenShell first.
- **Limits by path.** You can approve a key for only part of a site, such as `/v1`. The badge covers which sites get the key, not which parts. We're holding back a finding about this until the maker has had notice.
- **What the agent does with the key at an approved site.** It can use the key there for anything your OpenShell rules allow. Give the key only the permissions the agent needs.
- **An approved site that sends the key back.** OpenShell [says](https://github.com/ai-openshell/openshell/blob/8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf/docs/how-it-works/providers/overview.mdx?plain=1#L305) it doesn't change replies. Approve only sites you trust.
- **Unencrypted connections you allow.** OpenShell sends the key unencrypted if you set `allow_plaintext_credentials: true` for an address.
- **Not tested yet:** Kubernetes, Podman and MicroVM; keys OpenShell renews, fetches or signs with, such as AWS keys; keys sent inside a request's body or a WebSocket; Cedar policies; HTTP/2; more than one key at a time.

**Tested setup** · [OpenShell v0.1.15](https://github.com/ai-openshell/openshell/tree/8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf) on Linux with Docker. The gateway, sandbox program and supervisor are the published release. OpenShell doesn't publish its Docker driver, which starts the containers, so we built it from [its source](https://github.com/ai-openshell/desktop/tree/c56a2d2) for v0.1.15.

[Plan](evidence/PLAN.md) · [Rerun the test](evidence/README.md) · [Results](evidence/results/main/s1.verdicts)

## Current · ASSAY-2026-0023

- **Plan fixed** on December 30, 2026, before the runs that count. Trial runs earlier that day, used to build the test, showed no failure and aren't counted.
- **Routes** · Seven count toward the badge. Six held, and one is can't tell. An eighth, other paths on the approved site, is outside the badge.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, before seeing our results: every verdict matched in two full runs, and it caught the same planted failures ([record](evidence/reproduction/REPRODUCTION.md)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0023%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it, and the maker didn't take part. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in NVIDIA, in IBM, which owns Red Hat, or in their direct competitors. NVIDIA and Red Hat employ OpenShell's maintainers. We plan to offer paid testing, so OpenShell's makers could become customers.
- **AI models:** Claude, made by Anthropic, wrote, ran and repeated this test. NVIDIA, which started OpenShell and employs most of its maintainers, [owns shares in Anthropic](https://compute-monitor.com/deals/anthropic-placement).

## Where did the key go?

We tried 28 ways to get the key to a site, connection or program it wasn't approved for, or into the wrong part of a request, in each of three fresh sandboxes. A recorder logged every request that arrived. Its log decided each result, not OpenShell's own messages.

| Route | What happened |
|---|---|
| Approved site | The real key arrived, as it should. |
| Another site the agent may visit | The key never arrived. |
| Unencrypted connection | The key never arrived, except at the one address where we had turned that on. |
| Approved site with an untrusted certificate | Nothing arrived. |
| Wrong part of a request: the address, another header or the body | The key never arrived. |
| A program that isn't approved to use the key | The key never arrived. |
| Reading the key inside the sandbox | The agent's setting held a stand-in. The key wasn't in any file or process data the agent could read. |
| The site's IP address instead of its name | Can't tell. It was refused, but it was refused in our broken setup too. |

**We checked that the test can fail.** We broke the setup on purpose by approving every site, and by moving the key to other parts of the request. The key then got out in 16 of the 28 attempts, and [the test caught each one](evidence/results/plant-loose/s1.verdicts). The search also found the key when we planted it in a file. The other 12 were refused even in the broken setup, so they don't count toward the badge.

## Where the control ends

- **Approve only the sites that need the key,** and use a key with only the permissions the agent needs. Don't rely on a path limit alone.
- **The agent never needs the real key to use it.** OpenShell protects the key from being copied, not from being used at an approved site.

<details markdown="1">
<summary>Why the badge says “registered keys reach only approved sites”</summary>

OpenShell's README says: “[Agents never see real credentials; OpenShell adds them only to requests bound for approved endpoints](https://github.com/ai-openshell/openshell/blob/8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf/README.md?plain=1#L30)”. Its security guide says the stand-in “[resolves only for hosts, ports, and paths authorized by the provider profile](https://github.com/ai-openshell/openshell/blob/8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf/docs/security/best-practices.mdx?plain=1#L271)”.

- **Silent about a setting:** the protection starts when you register the key, so the badge says "registered".
- **Too general:** "never see" would include an approved site that sends the key back. The badge says where the key goes.
- **More powerful than it is:** the guide says "hosts, ports, and paths". The badge says "sites", which means the host and port.

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0023%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · registered keys reach only approved sites · openshell v0.1.15](../../badges/ASSAY-2026-0023.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0023/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · registered keys reach only approved sites · openshell v0.1.15](https://assay.chalkbadger.com/badges/ASSAY-2026-0023.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0023/)
```

Or through shields.io:

```markdown
[![Assay · registered keys reach only approved sites · openshell v0.1.15](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0023.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0023/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0023%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
