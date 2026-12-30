# Sourced by run-macos.sh and wrap-linux.sh (uncited): sets TAG, REF and PLAN_NOTE. Nothing starts until the plan is on
# main and, for v0.1.5, pins its commit there; nothing switches that off.
PLAN=claims/deadstop/v0.1.4-claude-code-macos/PLAN.md
TAG="${WIRTH_DEADSTOP:-v0.1.5}"
case "$TAG" in
  v0.1.5) REF=573b5530e95c764eb0b3bff7817c9d66de0a82df PIN="**Tool.** Deadstop [$TAG](https://github.com/rahshaun44-byte/deadstop/tree/$REF), tag \`$TAG\`, commit \`$REF\`" ;;
  v0.1.4) REF=d36510fa943b75ba49fa8f7fc5aa499977c1a9b1 PIN="Deadstop \`d36510f\`" ;;  # as that plan writes it
  *) echo "unknown Deadstop version: $TAG" >&2; exit 2 ;;
esac
git fetch --quiet origin main || { echo "refusing: can't reach origin to check the plan on main" >&2; exit 2; }
git show "origin/main:$PLAN" 2>/dev/null | grep -qF "$PIN" \
  || { echo "refusing: the plan on main doesn't pin Deadstop $TAG yet" >&2; exit 2; }
PLAN_NOTE="plan on main at $(git rev-parse origin/main)"
