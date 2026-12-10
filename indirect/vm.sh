#!/usr/bin/env bash
# Run on the Mac. Only the explicitly listed source files go to the VM.
set -euo pipefail
cd "$(dirname "$0")/.."
host=niobium
base=ec-hackathon-80
case ${1:-setup} in
 setup)
   files=(app/common.h indirect/{build.sh,CMakeLists.txt,candidate.niob,keygen.cpp,encrypt.cpp,server.cpp,decrypt.cpp,run.py,execute.py,reference.py,oracle_check.py})
   COPYFILE_DISABLE=1 tar -cf - "${files[@]}" | ssh "$host" "umask 077; mkdir -p ~/$base && cd ~/$base && tar -xf -"
   ssh "$host" "cd ~/$base && bash -s" <<'REMOTE'
set -eu
export PATH="$HOME/.local/bin:$PATH"
export NIOBIUM_CLIENT_DIR="$HOME/niobium-client"
test -d "$NIOBIUM_CLIENT_DIR/dsl_fhe" || { echo 'Expected the existing SDK at ~/niobium-client'; exit 1; }
df -h /tmp
free -h
mkdir -p .build/indirect/generated
bash indirect/build.sh --native
python3 indirect/run.py --native --runner-label niobium-vm --witnesses 80 --case aligned --cpu
command -v fog || { echo 'Locate the existing Fog CLI and add it to ~/.local/bin'; find "$HOME/niobium-client" -type f -name fog; exit 1; }
REMOTE
   ;;
 login)
   echo "Fog may display the new API key. Keep the login output private." >&2
   ssh -t "$host" 'export PATH="$HOME/.local/bin:$PATH"; fog login'
   ;;
 run)
   scenario=${2:-aligned}
   case "$scenario" in aligned|staggered|alternate|withheld) ;; *) echo 'Unknown scenario' >&2; exit 2;; esac
   ssh "$host" "cd ~/$base && python3 indirect/run.py --native --runner-label niobium-vm --witnesses 80 --case $scenario"
   bash indirect/vm.sh fetch
   ;;
 fetch)
   mkdir -p runs/indirect-80
   scp "$host:$base/runs/indirect-80/niobium-vm-fog-*.json" runs/indirect-80/
   python3 indirect/compare80.py
   ;;
 *) echo 'Usage: bash indirect/vm.sh setup|login|run [scenario]|fetch' >&2; exit 2;;
esac
