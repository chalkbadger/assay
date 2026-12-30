# Sourced by run-replay.sh and run-live.sh: sets TAG, REF, IMAGE and PLAN_NOTE for the Deadstop under test.
# WIRTH_DEADSTOP is v0.1.5 (default, as published) or v0.1.4.
TAG="${WIRTH_DEADSTOP:-v0.1.5}"
PLAN_NOTE="PLAN.md in this folder"
case "$TAG" in
  v0.1.4) REF=d36510fa943b75ba49fa8f7fc5aa499977c1a9b1 IMAGE=deadstop-cc-assay:dev ;;
  v0.1.5) REF=573b5530e95c764eb0b3bff7817c9d66de0a82df IMAGE=deadstop-cc-assay:v0.1.5 ;;
  *) echo "unknown Deadstop version: $TAG" >&2; exit 2 ;;
esac
