#!/bin/bash
# xrtest.sh "<명령들>" : 가짜 헤드셋 안에서 명령대로 돌리고 shots/xr/ 에 사진
S=/tmp/claude-0/s/083576543665/scratchpad; export XDG_RUNTIME_DIR=$S/xr; mkdir -p $XDG_RUNTIME_DIR $S/shots/xr; chmod 700 $XDG_RUNTIME_DIR; rm -f $XDG_RUNTIME_DIR/monado*
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json XR_RUNTIME_JSON=/usr/share/openxr/1/openxr_monado.json OXR_VIEWPORT_SCALE_PERCENTAGE=${VS:-400}
mkfifo -m 600 $XDG_RUNTIME_DIR/in 2>/dev/null; exec 9<>$XDG_RUNTIME_DIR/in
if [ -n "$REMOTE" ]; then mkdir -p $S/xr/cfg/monado; echo '{"active":"remote","remote":{"version":0,"port":4242}}' > $S/xr/cfg/monado/config_v0.json; export XDG_CONFIG_HOME=$S/xr/cfg; SIM=0; else SIM=1; fi
([ $SIM = 1 ] && export SIMULATED_ENABLE=1; SIMULATED_LEFT=${LC:-simple} SIMULATED_RIGHT=${RC:-simple} XRT_COMPOSITOR_NULL=1 monado-service <&9 > $S/xr/mon.log 2>&1) &
sleep 2; cd /home/user/Drive/pnu-vr/godot
xvfb-run -a -s "-screen 0 1000x600x24" timeout ${TO:-110} godot --xr-mode on --path . --rendering-driver opengl3 --audio-driver Dummy --resolution 1000x600 --script res://tools/xrtest.gd -- $S/shots/xr "$1" > $S/xr/app.log 2>&1
kill $(cat $XDG_RUNTIME_DIR/monado.pid 2>/dev/null) 2>/dev/null; exec 9>&-; grep -E "^xr|at \(|SCRIPT|SHADER|ERROR|error|boot|WARN" $S/xr/app.log | grep -v "XR_ERROR_PATH\|Frame late" | sort -u | cut -c1-240 | head -40
