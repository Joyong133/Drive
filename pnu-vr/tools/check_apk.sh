#!/bin/bash
# APK 확인:  tools/check_apk.sh <apk> [사진.png]
# APK 를 풀어서, 안에 든 것과 같은 설정의 배포용 엔진(tools/build_engine.sh check)으로 그대로 켜 본다.
# 정문까지 들어가야 통과. 스크립트·셰이더 오류가 하나라도 있으면 실패.
APK=$(realpath "$1"); BIN=${GODOT_CHECK:-/home/user/godotengine/godot/bin/godot.linuxbsd.template_release.x86_64.llvm}; TMO=${TMO:-150}
[ -x "$BIN" ] || { echo "배포용 시험 엔진이 없다: tools/build_engine.sh check"; exit 2; }
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; unzip -q -o "$APK" "assets/*" -d "$D" || exit 2; cp "$BIN" "$D/assets/pnu"; cd "$D/assets"
export HOME=$D/home XDG_DATA_HOME=$D/home/d XDG_CONFIG_HOME=$D/home/c XDG_CACHE_HOME=$D/home/k; mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
xvfb-run -a -s "-screen 0 960x540x24" bash -c "timeout $TMO stdbuf -oL -eL ./pnu --xr-mode off --rendering-driver ${DRV:-opengl3_es} --audio-driver Dummy --resolution 960x540 > '$D/log' 2>&1 & P=\$!; for i in \$(seq $TMO); do sleep 1; grep -q '^boot ' '$D/log' && { sleep 3; [ -n '$2' ] && import -window root '$2'; break; }; kill -0 \$P 2>/dev/null || break; done; kill \$P 2>/dev/null; wait \$P 2>/dev/null"
E=$(grep -cE "SCRIPT ERROR|SHADER ERROR|Parse Error|Failed to load|Condition .* is true|Parameter .* is null" "$D/log"); B=$(grep "^boot " "$D/log")
if [ -n "$B" ] && [ "$E" = 0 ]; then echo "통과: $B"; else echo "실패: 부팅 '${B:-안 됨}', 오류 $E"; grep -E "ERROR|Condition|Parameter" -A1 "$D/log" | head -${MAX:-20} | cut -c1-240; exit 1; fi
