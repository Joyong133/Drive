#!/bin/bash
# 메시 단순화 라이브러리(lod.py, ground.py 가 씀): 고도 소스에 들어 있는 meshoptimizer 를 그대로 빌드한다
#   tools/build_meshopt.sh [결과.so]
set -e
GODOT_SRC=${GODOT_SRC:-/home/user/godotengine/godot}; O=${1:-/home/user/work/lib/libmeshopt.so}; mkdir -p "$(dirname "$O")"
cd "$GODOT_SRC/thirdparty/meshoptimizer" && g++ -O2 -shared -fPIC -std=c++17 *.cpp -o "$O" && ls -la "$O"
