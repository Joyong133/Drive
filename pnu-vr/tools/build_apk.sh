#!/bin/bash
# APK 만들기:  tools/build_apk.sh [출력경로]
set -e
cd "$(dirname "$0")/../godot"; OUT=${1:-/home/user/work/apk/PNU-VR.apk}; mkdir -p "$(dirname "$OUT")"
export ANDROID_HOME=${ANDROID_HOME:-/home/user/android-sdk}
# 서명키는 저장소에 넣지 않는다. 없으면 이 컴퓨터에만 새로 만든다.
K=$HOME/keys; mkdir -p "$K"; chmod 700 "$K"
if [ -z "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH" ]; then
  [ -s "$K/pass" ] || head -c 18 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' > "$K/pass"
  [ -s "$K/quest.keystore" ] || keytool -genkeypair -keystore "$K/quest.keystore" -alias pnuvr -storepass "$(cat $K/pass)" -keypass "$(cat $K/pass)" -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=PNU VR Campus" >/dev/null 2>&1
  export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="$K/quest.keystore" GODOT_ANDROID_KEYSTORE_RELEASE_USER=pnuvr GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="$(cat $K/pass)"
fi
rm -f "$OUT"
timeout ${TMO:-580} godot --headless --path . --install-android-build-template --export-release Quest "$OUT" > /tmp/export.log 2>&1 || true
grep -E 'ERROR|FAILED|error:|What went wrong|BUILD' -A3 /tmp/export.log | grep -vE '^--$|adb|daemon' | head -${LINES_MAX:-25} | cut -c1-300
ls -la "$OUT"
