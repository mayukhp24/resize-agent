#!/usr/bin/env bash
# Build wrk2, our load generator (D-017), and put it in ~/.local/bin. No sudo, and no compiler on the laptop.
#   bash scripts/loadgen/build.sh        (about 2 minutes, needs internet)
#
# The official wrk2 (giltene/wrk2, pinned commit) plus the fixes in patches/ is compiled in a throwaway pod, from the Go
# image the cluster already has (it contains a C compiler). Two programs come out:
#   wrk2           with our fixes; use this one
#   wrk2-official  with only the build fix (0000), without which it doesn't start; used to show what the other fixes
#                  change (scripts/checks/loadgen)
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../cluster/lib.sh"
need_user

commit=44a94c17d8e6a0bac8559b53da76848e430cb7a7     # newest commit of the official wrk2, 23 Sep 2019
image=docker.io/library/golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c
pod=wrk2-build
dest=$HOME/.local/bin
tmp=$(mktemp -d)
cleanup() { rm -rf "$tmp"; kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null; }
trap cleanup EXIT

step "Source: the official wrk2 at ${commit:0:7}, and a second copy with our fixes"
git clone --quiet https://github.com/giltene/wrk2.git "$tmp/official"
git -C "$tmp/official" checkout --quiet --detach "$commit"
[ "$(git -C "$tmp/official" rev-parse HEAD)" = "$commit" ] || die "wrong wrk2 commit"
patches=$REPO_DIR/scripts/loadgen/patches
git -C "$tmp/official" apply "$patches/0000-build-fix.patch"
cp -r "$tmp/official" "$tmp/fixed"
for p in "$patches"/000[1-9]-*.patch; do
  echo "applying ${p##*/}"
  git -C "$tmp/fixed" apply "$p"
done

step "Throwaway pod with a compiler"
kubectl delete pod "$pod" --ignore-not-found --wait=true > /dev/null
kubectl run "$pod" --image="$image" --restart=Never --command -- sleep 1800
kubectl wait --for=condition=Ready "pod/$pod" --timeout=300s
in_pod() { kubectl exec -i "$pod" -- sh -c "$1"; }
tar -C "$tmp" -c official fixed | in_pod 'mkdir /src && tar -x --no-same-owner -C /src'
in_pod 'apt-get update -qq && apt-get install -qq -y --no-install-recommends libssl-dev zlib1g-dev > /dev/null 2>&1 && gcc --version | head -1 && dpkg-query -W libssl-dev zlib1g-dev'

step "Compile both"
for v in official fixed; do
  # wrk2's own Makefile isn't safe to run in parallel before LuaJIT is built
  in_pod "cd /src/$v && make > build.log 2>&1 || { tail -40 build.log; exit 1; }; grep -c warning: build.log || true; ls -l wrk"
done

step "Copy the programs to $dest"
mkdir -p "$dest"
in_pod 'cat /src/fixed/wrk'    > "$tmp/wrk2"
in_pod 'cat /src/official/wrk' > "$tmp/wrk2-official"
install -m 755 "$tmp/wrk2" "$tmp/wrk2-official" "$dest/"
ldd "$dest/wrk2" | grep -q "not found" && die "wrk2 needs a library this machine doesn't have: $(ldd "$dest/wrk2")"
for v in wrk2 wrk2-official; do
  sha256sum "$dest/$v"
  "$dest/$v" -v 2>&1 | grep Copyright || true
done
