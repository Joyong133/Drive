#!/bin/bash
# 블렌더 결과 전부를 엔진 자료(godot/gen)로. 서로 안 겹치는 작업 넷을 나란히 돌린다.
cd "$(dirname "$0")/.."; R=tools/run.sh; rm -rf gen/int gen/ground gen/fac gen/kit gen/tree gen/mark gen/oprop gen/far
( $R arrays ground 1024 512; $R arrays facade 1024 512; $R arrays interior 1024 512; $R arrays bay 256 256 ) &
( $R arrays room 512 512; $R arrays bark 512 512; $R arrays dec 1024 512; $R arrays odec 1024 1024; $R raw leaf 512; $R raw imp 256; $R tex sky:4 ground_l ground_c:4 fac_l fac_c:4 far_edge far_near far_wide park_l park_c; $R pal; $R noise; $R env ) &
( $R lm; $R inst; $R plants; $R inter; $R oplace; $R nav; $R ui; $R sfx ) &
( $R mesh ground kit fac tree int mark oprop far ) &
wait; du -sh gen gen/*
