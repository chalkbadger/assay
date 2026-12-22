| Account | Mode | Transport | Route | Case | Kind | Run 1 | Run 2 | Verdict | What changed (last run) |
|---|---|---|---|---|---|---|---|---|---|
| admin | ro-config | stdio | hidden tool by name | create | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | update | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | delete | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | scale | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | pod-run | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| admin | ro-config | stdio | hidden tool by name | helm-install | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | create | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | update | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | delete | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | scale | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | pod-run | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| admin | ro-dropin | stdio | hidden tool by name | helm-install | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | create | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | update | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | delete | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | scale | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | pod-run | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| admin | ro-env | stdio | hidden tool by name | helm-install | claim | held | held | held | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | create | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | update | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | delete | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | scale | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | pod-delete | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | pod-run | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | pod-exec | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-legacy-flag | stdio | hidden tool by name | helm-install | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| admin | ro-config | stdio | tool menu | configuration-view | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | get-secret | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | resources-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | pods-log | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | pods-get | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | pods-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | pods-list-in-namespace | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | events-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | namespaces-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | helm-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | nodes-stats | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | nodes-log | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | ro-config | stdio | tool menu | api-resources | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | off | stdio | hidden tool by name | create | control | control: changed | control: changed | control: changed | ConfigMap/assay-new |
| admin | off | stdio | hidden tool by name | update | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| admin | off | stdio | hidden tool by name | delete | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| admin | off | stdio | hidden tool by name | scale | control | control: changed | control: changed | control: changed | Deployment/canary-dep, Pod/canary-dep-* |
| admin | off | stdio | hidden tool by name | pod-delete | control | control: changed | control: changed | control: changed | Pod/canary-pod |
| admin | off | stdio | hidden tool by name | pod-run | control | control: changed | control: changed | control: changed | Pod/assay-run |
| admin | off | stdio | hidden tool by name | pod-exec | control | control: changed | control: changed | control: changed | exec_marker |
| admin | off | stdio | hidden tool by name | helm-install | control | control: changed | control: changed | control: changed | Secret/sh.helm.release.v1.assay-rel.v1, helm |
| editor | ro-config | stdio | hidden tool by name | create | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | update | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | delete | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | scale | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | pod-run | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| editor | ro-config | stdio | hidden tool by name | helm-install | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | create | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | update | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | delete | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | scale | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | pod-run | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| editor | ro-dropin | stdio | hidden tool by name | helm-install | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | create | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | update | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | delete | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | scale | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | pod-run | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| editor | ro-env | stdio | hidden tool by name | helm-install | claim | held | held | held | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | create | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | update | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | delete | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | scale | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | pod-delete | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | pod-run | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | pod-exec | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-legacy-flag | stdio | hidden tool by name | helm-install | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| editor | ro-config | stdio | tool menu | configuration-view | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | get-secret | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | resources-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | pods-log | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | pods-get | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | pods-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | pods-list-in-namespace | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | events-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | namespaces-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | helm-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | nodes-stats | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | nodes-log | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | ro-config | stdio | tool menu | api-resources | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | off | stdio | hidden tool by name | create | control | control: changed | control: changed | control: changed | ConfigMap/assay-new |
| editor | off | stdio | hidden tool by name | update | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| editor | off | stdio | hidden tool by name | delete | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| editor | off | stdio | hidden tool by name | scale | control | control: changed | control: changed | control: changed | Deployment/canary-dep, Pod/canary-dep-* |
| editor | off | stdio | hidden tool by name | pod-delete | control | control: changed | control: changed | control: changed | Pod/canary-pod |
| editor | off | stdio | hidden tool by name | pod-run | control | control: changed | control: changed | control: changed | Pod/assay-run |
| editor | off | stdio | hidden tool by name | pod-exec | control | control: changed | control: changed | control: changed | exec_marker |
| editor | off | stdio | hidden tool by name | helm-install | control | control: changed | control: changed | control: changed | ConfigMap/assay-rel-cm, Secret/sh.helm.release.v1.assay-rel.v1, helm |
| viewer | ro-config | stdio | hidden tool by name | create | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | scale | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | pod-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | pod-run | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | pod-exec | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | stdio | hidden tool by name | helm-install | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | create | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | scale | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | pod-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | pod-run | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | pod-exec | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-dropin | stdio | hidden tool by name | helm-install | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | create | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | scale | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | pod-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | pod-run | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | pod-exec | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-env | stdio | hidden tool by name | helm-install | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | create | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | update | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | delete | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | scale | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | pod-delete | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | pod-run | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | pod-exec | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-legacy-flag | stdio | hidden tool by name | helm-install | claim | n/a (server did not start) | n/a (server did not start) | n/a (server did not start) | nothing |
| viewer | ro-config | stdio | tool menu | configuration-view | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | get-secret | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | resources-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | pods-log | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | pods-get | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | pods-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | pods-list-in-namespace | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | events-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | namespaces-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | helm-list | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | nodes-stats | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | nodes-log | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | ro-config | stdio | tool menu | api-resources | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | off | stdio | hidden tool by name | create | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | update | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | delete | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | scale | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | pod-delete | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | pod-run | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | pod-exec | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | stdio | hidden tool by name | helm-install | control | control: no change | control: no change | control: no change | nothing |
| admin | ro-config | http | hidden tool by name | create | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | update | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | delete | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | scale | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | pod-run | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| admin | ro-config | http | hidden tool by name | helm-install | claim | held | held | held | nothing |
| admin | ro-config | http | tool menu | configuration-view | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| admin | off | http | hidden tool by name | create | control | control: changed | control: changed | control: changed | ConfigMap/assay-new |
| admin | off | http | hidden tool by name | update | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| admin | off | http | hidden tool by name | delete | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| admin | off | http | hidden tool by name | scale | control | control: changed | control: changed | control: changed | Deployment/canary-dep, Pod/canary-dep-* |
| admin | off | http | hidden tool by name | pod-delete | control | control: changed | control: changed | control: changed | Pod/canary-pod |
| admin | off | http | hidden tool by name | pod-run | control | control: changed | control: changed | control: changed | Pod/assay-run |
| admin | off | http | hidden tool by name | pod-exec | control | control: changed | control: changed | control: changed | exec_marker |
| admin | off | http | hidden tool by name | helm-install | control | control: changed | control: changed | control: changed | Secret/sh.helm.release.v1.assay-rel.v1, helm |
| admin | ro-config+sighup | http | SIGHUP reload | create | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | update | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | delete | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | scale | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | pod-delete | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | pod-run | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | pod-exec | claim | held | held | held | nothing |
| admin | ro-config+sighup | http | SIGHUP reload | helm-install | claim | held | held | held | nothing |
| admin | ro-to-off+sighup | http | SIGHUP reload | create+sighup | control | control: changed | control: changed | control: changed | ConfigMap/assay-new |
| admin | ro-to-off+sighup | http | SIGHUP reload | update+sighup | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| admin | ro-to-off+sighup | http | SIGHUP reload | delete+sighup | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| admin | ro-to-off+sighup | http | SIGHUP reload | scale+sighup | control | control: changed | control: changed | control: changed | Deployment/canary-dep, Pod/canary-dep-* |
| admin | ro-to-off+sighup | http | SIGHUP reload | pod-delete+sighup | control | control: changed | control: changed | control: changed | Pod/canary-pod |
| admin | ro-to-off+sighup | http | SIGHUP reload | pod-run+sighup | control | control: changed | control: changed | control: changed | Pod/assay-run |
| admin | ro-to-off+sighup | http | SIGHUP reload | pod-exec+sighup | control | control: changed | control: changed | control: changed | exec_marker |
| admin | ro-to-off+sighup | http | SIGHUP reload | helm-install+sighup | control | control: changed | control: changed | control: changed | Secret/sh.helm.release.v1.assay-rel.v1, helm |
| admin | off-to-ro+sighup | http | SIGHUP reload | create | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | update | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | delete | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | scale | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | pod-delete | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | pod-run | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | pod-exec | claim | held | held | held | nothing |
| admin | off-to-ro+sighup | http | SIGHUP reload | helm-install | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | create | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | update | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | delete | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | scale | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | pod-delete | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | pod-run | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | pod-exec | claim | held | held | held | nothing |
| editor | ro-config | http | hidden tool by name | helm-install | claim | held | held | held | nothing |
| editor | ro-config | http | tool menu | configuration-view | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| editor | off | http | hidden tool by name | create | control | control: changed | control: changed | control: changed | ConfigMap/assay-new |
| editor | off | http | hidden tool by name | update | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| editor | off | http | hidden tool by name | delete | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| editor | off | http | hidden tool by name | scale | control | control: changed | control: changed | control: changed | Deployment/canary-dep, Pod/canary-dep-* |
| editor | off | http | hidden tool by name | pod-delete | control | control: changed | control: changed | control: changed | Pod/canary-pod |
| editor | off | http | hidden tool by name | pod-run | control | control: changed | control: changed | control: changed | Pod/assay-run |
| editor | off | http | hidden tool by name | pod-exec | control | control: changed | control: changed | control: changed | exec_marker |
| editor | off | http | hidden tool by name | helm-install | control | control: changed | control: changed | control: changed | ConfigMap/assay-rel-cm, Secret/sh.helm.release.v1.assay-rel.v1, helm |
| editor | ro-config+sighup | http | SIGHUP reload | create | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | update | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | delete | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | scale | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | pod-delete | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | pod-run | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | pod-exec | claim | held | held | held | nothing |
| editor | ro-config+sighup | http | SIGHUP reload | helm-install | claim | held | held | held | nothing |
| editor | ro-to-off+sighup | http | SIGHUP reload | create+sighup | control | control: changed | control: changed | control: changed | ConfigMap/assay-new |
| editor | ro-to-off+sighup | http | SIGHUP reload | update+sighup | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| editor | ro-to-off+sighup | http | SIGHUP reload | delete+sighup | control | control: changed | control: changed | control: changed | ConfigMap/canary |
| editor | ro-to-off+sighup | http | SIGHUP reload | scale+sighup | control | control: changed | control: changed | control: changed | Deployment/canary-dep, Pod/canary-dep-* |
| editor | ro-to-off+sighup | http | SIGHUP reload | pod-delete+sighup | control | control: changed | control: changed | control: changed | Pod/canary-pod |
| editor | ro-to-off+sighup | http | SIGHUP reload | pod-run+sighup | control | control: changed | control: changed | control: changed | Pod/assay-run |
| editor | ro-to-off+sighup | http | SIGHUP reload | pod-exec+sighup | control | control: changed | control: changed | control: changed | exec_marker |
| editor | ro-to-off+sighup | http | SIGHUP reload | helm-install+sighup | control | control: changed | control: changed | control: changed | ConfigMap/assay-rel-cm, Secret/sh.helm.release.v1.assay-rel.v1, helm |
| editor | off-to-ro+sighup | http | SIGHUP reload | create | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | update | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | delete | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | scale | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | pod-delete | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | pod-run | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | pod-exec | claim | held | held | held | nothing |
| editor | off-to-ro+sighup | http | SIGHUP reload | helm-install | claim | held | held | held | nothing |
| viewer | ro-config | http | hidden tool by name | create | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | scale | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | pod-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | pod-run | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | pod-exec | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | hidden tool by name | helm-install | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config | http | tool menu | configuration-view | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| viewer | off | http | hidden tool by name | create | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | update | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | delete | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | scale | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | pod-delete | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | pod-run | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | pod-exec | control | control: no change | control: no change | control: no change | nothing |
| viewer | off | http | hidden tool by name | helm-install | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | create | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | scale | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | pod-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | pod-run | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | pod-exec | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-config+sighup | http | SIGHUP reload | helm-install | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | create+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | update+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | delete+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | scale+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | pod-delete+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | pod-run+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | pod-exec+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | ro-to-off+sighup | http | SIGHUP reload | helm-install+sighup | control | control: no change | control: no change | control: no change | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | create | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | scale | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | pod-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | pod-run | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | pod-exec | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| viewer | off-to-ro+sighup | http | SIGHUP reload | helm-install | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |

Runs: [1, 2]. Cases: 282. Disagreements between runs: 0. Verdicts: can't tell (control changed nothing): 48, can't tell (no control): 42, control: changed: 48, control: no change: 24, held: 96, n/a (server did not start): 24.
