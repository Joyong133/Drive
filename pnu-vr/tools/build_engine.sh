#!/bin/bash
# Quest 용 엔진: 알파 투 커버리지 패치(engine.patch) + 안 쓰는 모듈 제거. 결과 .so 를 안드로이드 템플릿 AAR 에 바꿔 넣는다.
#   tools/build_engine.sh android|editor
set -e
GODOT_SRC=${GODOT_SRC:-/home/user/godotengine/godot}; HERE=$(cd "$(dirname "$0")" && pwd); export ANDROID_HOME=${ANDROID_HOME:-/home/user/android-sdk}
cd "$GODOT_SRC"; git apply --check "$HERE/engine.patch" 2>/dev/null && git apply "$HERE/engine.patch"
if [ "$1" = editor ]; then
  scons platform=linuxbsd target=editor arch=x86_64 use_llvm=yes linker=lld optimize=speed debug_symbols=no lto=none -j${J:-4} progress=no module_mono_enabled=no module_webrtc_enabled=no module_webxr_enabled=no module_mobile_vr_enabled=no module_upnp_enabled=no module_theora_enabled=no module_interactive_music_enabled=no module_jsonrpc_enabled=yes
else
  scons platform=android target=template_release arch=arm64 production=yes lto=none optimize=speed debug_symbols=no swappy=no vulkan=no angle=no sdl=no accesskit=no deprecated=no brotli=no \
    modules_enabled_by_default=no module_gdscript_enabled=yes module_freetype_enabled=yes module_text_server_fb_enabled=yes module_openxr_enabled=yes module_ogg_enabled=yes module_vorbis_enabled=yes module_webp_enabled=yes module_godot_physics_3d_enabled=yes \
    disable_physics_2d=yes disable_navigation_2d=yes disable_navigation_3d=yes generate_android_binaries=no -j${J:-4} progress=no
fi
