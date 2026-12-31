# OpenShell v0.1.15: rerun the credentials test

Needs Linux x86_64 with Landlock, Docker 28 or later on its default bridge (172.17.0.1), Python 3, openssl, git, curl, sudo (for two names in /etc/hosts), port 17670 free, about 10 GB of disk. No account or real key.

```bash
./setup.sh                      # once; downloads, and builds the Docker driver (about 5 to 15 minutes)
./run.sh results/main           # the test, 3 sandboxes, seconds
for p in loose query header path; do ./run.sh results/plant-$p $p; done   # planted failures
```

`W` sets where setup puts its files (default `~/openshell-assay`). Each result folder must be new. [The plan](PLAN.md) says what counts as a pass. Afterwards, remove the `assay.example` line from /etc/hosts.
