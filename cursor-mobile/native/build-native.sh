#!/usr/bin/env bash
# proot(+정적 talloc)를 Android용으로 빌드해 jniLibs 에 넣습니다.  사용법: build-native.sh <arm64-v8a|x86_64> <출력폴더>
# 필요: ANDROID_NDK_HOME, git, make, curl, readelf
set -euo pipefail
ABI=$1; OUT=$(realpath -m "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
CACHE=${CACHE:-$HERE/../.cache}; mkdir -p "$CACHE" "$OUT"; CACHE=$(realpath "$CACHE")
API=26
PROOT_COMMIT=38186ea7fbdd3b2dafdac8c60d441b4933694109
TALLOC_SHA=85ecf9e465e20f98f9950a52e9a411e14320bc555fa257d87697b7e7a9b1d8a6
case $ABI in arm64-v8a) T=aarch64 ;; x86_64) T=x86_64 ;; *) echo "abi?"; exit 1 ;; esac
TC=$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin
export CC="$TC/$T-linux-android$API-clang" STRIP="$TC/llvm-strip" OBJCOPY="$TC/llvm-objcopy" OBJDUMP="$TC/llvm-objdump"
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT

TAR=$CACHE/talloc_2.4.2.orig.tar.gz
[ -f "$TAR" ] || curl -fSL -o "$TAR" http://archive.ubuntu.com/ubuntu/pool/main/t/talloc/talloc_2.4.2.orig.tar.gz
echo "$TALLOC_SHA  $TAR" | sha256sum -c
tar -xf "$TAR" -C "$W"; cd "$W"/talloc-*
# talloc 은 파일 하나짜리라 waf 없이, 최소한의 replace.h 로 직접 컴파일합니다.
mkdir -p "$W/t/include" "$W/t/lib"
cat > "$W/t/replace.h" <<'H'
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <unistd.h>
#include <errno.h>
#include <sys/auxv.h>
#include <sys/types.h>
#define HAVE_VA_COPY 1
#define HAVE_CONSTRUCTOR_ATTRIBUTE 1
#define HAVE___ATTRIBUTE__ 1
#define HAVE_INTPTR_T 1
#define TALLOC_BUILD_VERSION_MAJOR 2
#define TALLOC_BUILD_VERSION_MINOR 4
#define TALLOC_BUILD_VERSION_RELEASE 2
#ifndef _PUBLIC_
#define _PUBLIC_
#endif
#ifndef MIN
#define MIN(a,b) ((a)<(b)?(a):(b))
#endif
#ifndef MAX
#define MAX(a,b) ((a)>(b)?(a):(b))
#endif
#define discard_const_p(type, ptr) ((type *)((uintptr_t)(ptr)))
H
cp talloc.h "$W/t/include/"
"$CC" -O2 -fPIC -I"$W/t" -I. -c talloc.c -o "$W/t/talloc.o"
"$TC/llvm-ar" rcs "$W/t/lib/libtalloc.a" "$W/t/talloc.o"

git -C "$W" init -q p && git -C "$W/p" fetch -q --depth 1 https://github.com/termux/proot $PROOT_COMMIT && git -C "$W/p" checkout -q FETCH_HEAD
cd "$W/p/src"
# 32비트 게스트는 쓰지 않습니다 (Cursor CLI 는 64비트 전용).
sed -i '/define HAS_LOADER_32BIT true/d' arch.h
CPPFLAGS="-I$W/t/include" LOADER_LDFLAGS="-Wl,-z,max-page-size=16384" LDFLAGS="-L$W/t/lib -Wl,-z,max-page-size=16384" \
  make -j"$(nproc)" PROOT_UNBUNDLE_LOADER=/nonexistent proot
"$STRIP" proot; "$STRIP" loader/loader
cp proot "$OUT/libproot.so"; cp loader/loader "$OUT/libprootloader.so"
ls -la "$OUT"
