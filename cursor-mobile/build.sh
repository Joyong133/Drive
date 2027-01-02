#!/usr/bin/env bash
# APK 한 번에 만들기.  사용법: ./build.sh [arm64|x64]   (기본 arm64 = 실제 폰, x64 = 에뮬레이터 시험용)
# 필요: Ubuntu/Debian, JDK 17+, gradle 8.9+, gawk, ANDROID_HOME (platform 35, build-tools 35, ndk 27.2.12479018)
set -euo pipefail
cd "$(dirname "$0")"
F=${1:-arm64}
export ANDROID_NDK_HOME=${ANDROID_NDK_HOME:-$ANDROID_HOME/ndk/27.2.12479018}
case $F in arm64) ABI=arm64-v8a; DEB=arm64 ;; x64) ABI=x86_64; DEB=amd64 ;; *) echo "arm64 또는 x64"; exit 1 ;; esac
[ -f "app/src/$F/jniLibs/$ABI/libproot.so" ] || native/build-native.sh $ABI "app/src/$F/jniLibs/$ABI"
[ -f "app/src/$F/assets/rootfs.tgz" ] || rootfs/fetch-assets.sh $DEB "app/src/$F/assets"
gradle -q ":app:assemble${F^}Release"
ls -la app/build/outputs/apk/"$F"/release/*.apk
