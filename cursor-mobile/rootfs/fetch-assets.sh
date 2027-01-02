#!/usr/bin/env bash
# APK에 넣을 리눅스 재료를 받습니다: 공식 Ubuntu Base 이미지(원본 그대로) + 추가로 설치할 .deb 묶음.
# 여기서는 아무것도 풀거나 설치하지 않습니다. 설치는 앱 첫 실행 때 폰에서 이뤄집니다.
# 사용법: fetch-assets.sh <arm64|amd64> <assets 폴더>      필요: curl, apt-get (Ubuntu/Debian)
set -euo pipefail
ARCH=$1; OUT=$(realpath -m "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
VER=24.04.5
PACKAGES="ca-certificates curl git openssh-client less nano procps ripgrep tzdata"
case $ARCH in
  arm64) SHA=a91d5a93010193712d346d761372b7c9db6dfcf093893161c64ca107f05914f2; MIRROR=http://ports.ubuntu.com/ubuntu-ports ;;
  amd64) SHA=e77b6f10c2590cef872b33ee9f635a0e3fd1f57fb074c0e52b5c7f56147a0c86; MIRROR=http://archive.ubuntu.com/ubuntu ;;
  *) echo "arch?"; exit 1 ;;
esac
CACHE=${CACHE:-$HERE/../.cache}; mkdir -p "$CACHE"
TGZ=$(realpath "$CACHE")/ubuntu-base-$VER-base-$ARCH.tar.gz
[ -f "$TGZ" ] || curl -fSL -o "$TGZ" "https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/$(basename "$TGZ")"
echo "$SHA  $TGZ" | sha256sum -c

# 이미지에 이미 설치된 패키지 목록을 기준으로, 부족한 의존성만 골라 받습니다.
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
chmod 755 "$W"; mkdir -p "$W"/{lists/partial,archives/partial,etc}
tar -xzOf "$TGZ" var/lib/dpkg/status 2>/dev/null > "$W/status" || tar -xzOf "$TGZ" ./var/lib/dpkg/status > "$W/status"
for s in noble noble-updates noble-security; do
  echo "deb [arch=$ARCH signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] $MIRROR $s main universe"
done > "$W/sources.list"
APT=(apt-get -q -o APT::Architecture="$ARCH" -o APT::Architectures="$ARCH" -o APT::Sandbox::User=root
  -o Dir::State::status="$W/status" -o Dir::State::lists="$W/lists" -o Dir::Cache="$W" -o Dir::Cache::archives="$W/archives"
  -o Dir::Etc::sourcelist="$W/sources.list" -o Dir::Etc::sourceparts=- -o Dir::Etc::preferencesparts=- )
"${APT[@]}" update
# shellcheck disable=SC2086
"${APT[@]}" install -y --no-install-recommends --download-only $PACKAGES

rm -rf "$OUT/rootfs.tgz" "$OUT/debs"; mkdir -p "$OUT/debs"
cp "$TGZ" "$OUT/rootfs.tgz"      # 확장자가 .gz 면 aapt 가 멋대로 풀어 버립니다
for f in "$W"/archives/*.deb; do n=$(basename "$f"); cp "$f" "$OUT/debs/${n//%3a/.}"; done
ls "$OUT/debs" | wc -l; du -sh "$OUT"
