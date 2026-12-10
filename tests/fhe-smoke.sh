#!/usr/bin/env bash
# Niobium integration smoke test. Runs 7 × 13 in an ephemeral container.
# Usage: bash tests/fhe-smoke.sh [--fog]
set -euo pipefail

case "${1:-}" in
  '') mode=local ;;
  --fog) mode=fog ;;
  -h|--help) printf 'Usage: bash tests/fhe-smoke.sh [--fog]\n'; exit 0 ;;
  *) printf 'Usage: bash tests/fhe-smoke.sh [--fog]\n' >&2; exit 2 ;;
esac
if (( $# > 1 )); then
  printf 'Usage: bash tests/fhe-smoke.sh [--fog]\n' >&2
  exit 2
fi

image=${FHE_IMAGE:-ghcr.io/niobiuminc/fhe-dev:latest}
command -v docker >/dev/null || { printf 'Docker is not on PATH.\n' >&2; exit 1; }
docker info --format '{{.ServerVersion}}' >/dev/null
if ! docker image inspect "$image" >/dev/null 2>&1; then
  printf 'Image not available locally. Run: docker pull %s\n' "$image" >&2
  exit 1
fi

args=(--rm --pull=never)
if [[ "$mode" == fog ]]; then
  fog_dir=${FOG_HOME:-"$HOME/.fog"}
  if [[ ! -s "$fog_dir/credentials" ]]; then
    printf 'Fog CLI credentials missing. Run fog login in the vendor container first.\n' >&2
    exit 1
  fi
  args+=(--mount "type=bind,source=$fog_dir,target=/root/.fog,readonly")
else
  # No remote service, host files, or credentials in the default test.
  args+=(--network none)
fi

docker run "${args[@]}" --entrypoint /bin/bash "$image" -c '
  set -euo pipefail
  cd build/examples
  run_dir=$(mktemp -d)
  ./mult_client "$run_dir" 7 13
  if [[ "$1" == fog ]]; then
    fog submit ./mult_server "$run_dir" --hollow --target=FOG
  else
    ./mult_server "$run_dir"
  fi
  result=$(./mult_decrypt "$run_dir")
  printf "%s\n" "$result"
  if ! printf "%s\n" "$result" | awk '\''
    $1 == "Result:" && $2 == 7 && $3 == "*" && $4 == 13 && $5 == "=" &&
    $6 ~ /^[+-]?[0-9]+([.][0-9]+)?([eE][+-]?[0-9]+)?$/ {
      delta = $6 - 91
      if (delta >= -0.001 && delta <= 0.001) pass = 1
    }
    END { exit !pass }
  '\''; then
    printf "FAIL: expected decrypted result 91 within 0.001.\n" >&2
    exit 1
  fi
  printf "PASS: %s Docker smoke test (7 x 13 = 91).\n" "$1"
' bash "$mode"
