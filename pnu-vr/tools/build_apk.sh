#!/bin/bash
# APK 만들기:  tools/build_apk.sh [출력경로]
set -e
T_=$(realpath "$(dirname "$0")"); cd "$T_/../godot"; OUT=${1:-/home/user/work/apk/PNU-VR.apk}; mkdir -p "$(dirname "$OUT")"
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
[ -s "$OUT" ] || { echo "APK 가 안 나왔다"; exit 1; }
# 다시 묶어서 작게(tools/pack_apk.py) 하고 새로 서명한다
PY=${PNU_PY:-/home/user/work/venv/bin/python}; BT=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
"$PY" "$T_/pack_apk.py" "$OUT" "$W/a.apk"
"$BT/zipalign" -f -p 4 "$W/a.apk" "$W/b.apk"
PNU_KP="$GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD" "$BT/apksigner" sign --ks "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH" --ks-key-alias "$GODOT_ANDROID_KEYSTORE_RELEASE_USER" --ks-pass env:PNU_KP --v4-signing-enabled false --out "$W/c.apk" "$W/b.apk"
"$BT/apksigner" verify "$W/c.apk"; "$BT/zipalign" -c -p 4 "$W/c.apk"; mv "$W/c.apk" "$OUT"
ls -la "$OUT"; [ $(stat -c %s "$OUT") -lt 104857600 ] || echo "주의: 100 MiB 를 넘는다(깃허브가 받지 않는다)"
