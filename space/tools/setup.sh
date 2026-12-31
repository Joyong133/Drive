#!/bin/bash
# 빌드 도구 준비 (Linux x86_64, JDK 17 필요). 사용: tools/setup.sh <도구 폴더>
set -e
T=$(realpath -m "${1:?도구를 받을 폴더를 지정하세요}"); P=$(cd "$(dirname "$0")/.." && pwd); V=4.6.3-stable; mkdir -p "$T"
R=https://github.com/godotengine/godot/releases/download/$V
[ -x "$T/Godot_v${V}_linux.x86_64" ] || { curl -fL -o "$T/g.zip" "$R/Godot_v${V}_linux.x86_64.zip"; unzip -oq "$T/g.zip" -d "$T"; rm "$T/g.zip"; }
D=~/.local/share/godot/export_templates/4.6.3.stable
[ -f "$D/android_source.zip" ] || { curl -fL -o "$T/t.tpz" "$R/Godot_v${V}_export_templates.tpz"; mkdir -p "$D"; unzip -ojq "$T/t.tpz" templates/android_source.zip templates/version.txt -d "$D"; rm "$T/t.tpz"; }
[ -d "$P/addons/godotopenxrvendors" ] || { curl -fL -o "$T/v.zip" https://github.com/GodotVR/godot_openxr_vendors/releases/download/5.1.0-stable/godotopenxrvendorsaddon.zip; unzip -oq "$T/v.zip" -d "$T/v"; mkdir -p "$P/addons"; cp -r "$(find "$T/v" -type d -name godotopenxrvendors | head -1)" "$P/addons/"; rm -rf "$T/v" "$T/v.zip"; }
[ -f "$P/android/build/build.gradle" ] || { mkdir -p "$P/android/build"; unzip -oq "$D/android_source.zip" -d "$P/android/build"; echo 4.6.3.stable > "$P/android/.build_version"; touch "$P/android/build/.gdignore"; }
grep -q 'dex { useLegacyPackaging' "$P/android/build/build.gradle" || sed -i '0,/^        jniLibs {$/s//        dex { useLegacyPackaging true }\n        jniLibs {/' "$P/android/build/build.gradle" # classes.dex 압축 (설치 파일 3MB 절약)
echo "완료. Godot 편집기 설정에서 Android SDK(플랫폼 36, build-tools 36)와 JDK 경로를 지정한 뒤:"
echo "  $T/Godot_v${V}_linux.x86_64 --headless --path $P --export-release Quest dist/EndlessVoyage.apk"
