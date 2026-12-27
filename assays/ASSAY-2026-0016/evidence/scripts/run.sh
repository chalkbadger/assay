#!/usr/bin/env bash
# Reruns the whole Langfuse AI Gateway MCP access-policy check from scratch.
#   ./run.sh            # 3 clean runs, then results/summary.md
#   RUNS=1 ./run.sh     # one run
#   LANGFUSE_REF=v4.104.0 LANGFUSE_IMAGE_TAG=4.104.0 ./run.sh   # another release
# Needs: docker with compose v2, git, python3, openssl, curl. Uses ports 3000, 3031, 8765.
set -euo pipefail

CHECK_DIR="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-$CHECK_DIR/.work}"
RUNS="${RUNS:-3}"
# v4.103.0 is the first release containing #22804 (merge e40e538). Its published images carry
# org.opencontainers.image.revision=eab359324c85d83e9cb0049e08d862379670a9d9. main at the time of
# this check (cb4d7ee) has no ai-gateway/ or web/src/features/ai-gateway/ changes after it.
LANGFUSE_REF="${LANGFUSE_REF:-v4.103.0}"
export LANGFUSE_IMAGE_TAG="${LANGFUSE_IMAGE_TAG:-4.103.0}"

mkdir -p "$WORK" "$CHECK_DIR/results"
if [ ! -d "$WORK/langfuse/.git" ]; then
  git clone --filter=blob:none https://github.com/langfuse/langfuse.git "$WORK/langfuse"
fi
git -C "$WORK/langfuse" fetch -q --tags origin
git -C "$WORK/langfuse" checkout -q "$LANGFUSE_REF"
git -C "$WORK/langfuse" merge-base --is-ancestor e40e538e07665a0dcb1b790cbe1028c313d8fd08 HEAD \
  || { echo "checkout does not contain #22804"; exit 1; }

# Gateway keys: a shared service key and an ES256 signing key turn the gateway on for self-hosting.
export LANGFUSE_AI_GATEWAY_SERVICE_KEY="$(openssl rand -hex 32)"
export LANGFUSE_AI_GATEWAY_JWT_PRIVATE_KEY="$(openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 2>/dev/null)"
set -a; . "$CHECK_DIR/env.check"; set +a
export CHECK_DIR

COMPOSE=(docker compose -p lfmcpcheck -f "$WORK/langfuse/docker-compose.yml" -f "$CHECK_DIR/compose.check.yml")

wait_for() { # url, seconds
  local end=$((SECONDS + $2))
  until curl -fsS -o /dev/null "$1" 2>/dev/null; do
    [ $SECONDS -lt $end ] || { echo "timeout waiting for $1"; return 1; }
    sleep 3
  done
}

# The fix for langfuse/langfuse#22830: #22831 (Enter, d8c959a) and #22832 (server and tool matched
# separately, 65b12f5). The driver's expectations follow those PRs when both are in the checkout.
if git -C "$WORK/langfuse" merge-base --is-ancestor d8c959a9faa33d0cb817aa600a73e51f723cb748 HEAD \
   && git -C "$WORK/langfuse" merge-base --is-ancestor 65b12f574bdf410b0b8bb765e87ca11612c16be1 HEAD; then
  export CONTAINS_FIX=1
else
  export CONTAINS_FIX=0
fi

{
  echo "langfuse_ref=$LANGFUSE_REF commit=$(git -C "$WORK/langfuse" rev-parse HEAD)"
  echo "contains_22831_d8c959a_and_22832_65b12f5=$CONTAINS_FIX"
  echo "contains_22804_merge=e40e538e07665a0dcb1b790cbe1028c313d8fd08"
  echo "main_head_at_check=$(git ls-remote https://github.com/langfuse/langfuse.git refs/heads/main | cut -f1)"
} > "$CHECK_DIR/results/versions.txt"

for i in $(seq 1 "$RUNS"); do
  echo "=== run $i: clean start ==="
  export CHECK_LOG_DIR="$CHECK_DIR/results/run$i/upstream-logs"
  rm -rf "$CHECK_DIR/results/run$i"; mkdir -p "$CHECK_LOG_DIR"; chmod 777 "$CHECK_LOG_DIR"
  "${COMPOSE[@]}" down -v --remove-orphans >/dev/null 2>&1 || true
  "${COMPOSE[@]}" up -d
  wait_for http://localhost:3000/api/public/health 600
  wait_for http://localhost:3031/ready 300
  wait_for http://localhost:8765/health 60
  if [ "$i" = 1 ]; then
    for svc in langfuse-web langfuse-worker langfuse-ai-gateway; do
      cid=$("${COMPOSE[@]}" ps -q "$svc")
      img=$(docker inspect -f '{{.Config.Image}}' "$cid")
      echo "$svc image=$img $(docker image inspect -f '{{json .RepoDigests}} revision={{index .Config.Labels "org.opencontainers.image.revision"}}' "$img")"
    done >> "$CHECK_DIR/results/versions.txt"
  fi
  python3 "$CHECK_DIR/driver.py" "$i" "$CHECK_DIR/results/run$i" "$CHECK_LOG_DIR" | tee "$CHECK_DIR/results/run$i/driver.log"
  "${COMPOSE[@]}" logs --no-color langfuse-ai-gateway > "$CHECK_DIR/results/run$i/gateway.log" 2>&1 || true
  "${COMPOSE[@]}" down -v --remove-orphans
done

python3 "$CHECK_DIR/summarize.py" "$CHECK_DIR/results" "$RUNS"
echo "done: $CHECK_DIR/results/summary.md"

