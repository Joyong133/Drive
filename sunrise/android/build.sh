#!/usr/bin/env bash
# 사용법: BT=<build-tools 폴더> PF=<android.jar> [KS=<keystore> KSPASS=<암호>] ./build.sh
set -euo pipefail
cd "$(dirname "$0")"; W=$(mktemp -d); mkdir -p "$W/web/web/sunrise" "$W/web/web/vendor" "$W/gen" "$W/cls" ../dist
cp -r ../index.html ../js ../assets ../vendor "$W/web/web/sunrise/"; cp -r ../../vendor/three "$W/web/web/vendor/"
"$BT/aapt2" compile --dir res -o "$W/res.zip"
"$BT/aapt2" link -o "$W/a.apk" -I "$PF" --manifest AndroidManifest.xml --java "$W/gen" -A "$W/web" "$W/res.zip"
javac -nowarn --release 11 -cp "$PF" -d "$W/cls" $(find src "$W/gen" -name '*.java') 2>&1 | grep -v -e JAVA_TOOL_OPTIONS -e '^warning' -e 'warnings\?$' || true
"$BT/d8" --release --min-api 29 --lib "$PF" --output "$W" $(find "$W/cls" -name '*.class') 2>&1 | grep -v JAVA_TOOL || true
(cd "$W" && zip -q a.apk classes.dex); "$BT/zipalign" -f 4 "$W/a.apk" "$W/b.apk"
KS="${KS:-debug.keystore}"; KSPASS="${KSPASS:-android}" # 공개된 디버그 키
"$BT/apksigner" sign --ks "$KS" --ks-pass "pass:$KSPASS" --out ../dist/Haemaji.apk "$W/b.apk" 2>&1 | grep -v JAVA_TOOL || true
"$BT/apksigner" verify --print-certs ../dist/Haemaji.apk 2>&1 | grep -v JAVA_TOOL | head -2; rm -rf "$W" ../dist/*.idsig
