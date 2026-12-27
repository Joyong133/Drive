# PNU-VR 설계 메모 (부산대학교 부산캠퍼스, Meta Quest 3 단독 실행 APK)

## 목표
- 실제 지도 자료(OSM/Overture 윤곽, Copernicus 30 m 지형) 위에 캠퍼스 전체를 짓는다.
- 캠퍼스 건물은 전부 입구로 들어가서 모든 층을 걸어 다닐 수 있다.
- Quest 3 단독 72 fps: 화면당 그리기 호출 400 안팎, 삼각형 100만 이하.
- APK 는 GitHub 파일 한도(100 MB) 아래.

## 큰 흐름
1. `blender/` 의 파이썬 스크립트를 Blender(bpy 5.3.1)로 실행 → 메시, 라이트맵, 질감, 배치표
2. `godot/tools/import_all.sh` 가 결과물을 엔진 자료(`godot/gen/`, 저장소에는 없음)로 바꾼다
3. Godot 4.7.2(수정판, `tools/engine.patch`) + Gradle → APK (Compatibility/GLES3, OpenXR)

작업 폴더는 환경 변수 `PNU_WORK`(기본 `/home/user/work`): `data`(내려받은 원본), `assets`(질감 원본), `tex`, `cache`, `export`.

## 처음부터 다시 만드는 순서
```
P=<bpy 가 깔린 파이썬>; cd blender
$P ../tools/fetch_overture.py                                     # 지도 자료
$P texarray.py 1024; $P signs.py; $P misc_tex.py; $P sky.py       # 질감, 하늘
$P terrain.py; $P infill.py                                       # 땅 높이, 빈터 채우기(처음 한 번만)
$P plaza.py solve; $P layout.py; $P kit.py; $P facade.py          # 넉넉한터 높이 → 구획 → 외벽 모듈 → 건물
$P ground.py; $P parkbake.py; $P gridz.py; $P trees.py leaf; $P trees.py tree; $P trees.py bark
$P plant.py; $P plant.py clear                                    # 나무 심기(처음 한 번) → 새 정원 자리 비우고 다시 심기
$P odec.py; $P outprop.py bake $($P outprop.py names)             # 바깥 간판 그림, 소품(물 wat* 은 gridz 다음이어야 한다)
$P porch.py; $P export_ground.py; $P oplace.py; $P far.py; $P plantexp.py
$P misc_tex.py; $P baytex.py; $P winview.py; $P decal.py          # 창 구멍 표, 멀리 보이는 외벽 그림, 창 너머 방, 실내 그림
# 건물이나 바닥을 고친 뒤에는 ../tools/dev/outall.sh 가 plaza 부터 far 까지 차례로 돌린다(3분 남짓)
# 바닥만 고친 뒤에는 ../tools/dev/outground.sh
# 야외 조명(4코어에서 30분 남짓)
$P bake_ext.py ground 1 32; $P lmpack.py ground; $P bake_ext.py roof 1 32; $P bake_ext.py wall 1 32; $P lmpack.py fac; $P plantexp.py
# 실내 조명: 방 모듈 66개 + 작은 휴게칸 27개 + 큰 공간 42곳 (SPP=40, 네 개씩 나란히)
$P roombake.py bake; $P roombake.py props; $P roombake.py refu; $P roombake.py holes; $P roombake.py pack
$P roombake.py stale                                              # 건물을 고친 뒤: 모양이 바뀌어 다시 구워야 하는 모듈 찾기
$P inter.py                                                       # pack 이 export/int 를 비우므로 반드시 그다음. fac_lm.png 도 읽는다
$P leaf.py; $P nav.py; $P sfx.py; $P ui.py; $P lod.py             # lod.py 는 항상 맨 끝
$P -c "import lmpack; lmpack.expo()"                               # 눈 적응용 밝기 격자(export/nav/ex.raw)
$P blend.py campus.blend                                          # 블렌더로 열어 볼 파일(선택)
$P blend.py inside 31 library.blend                               # 건물 하나를 안까지(선택). 번호는 export/fac/bld.json 의 열쇠
cd ../godot; tools/import_all.sh
cd ..; tools/build_meshopt.sh; tools/build_engine.sh android; tools/setup_android.sh; tools/build_apk.sh
tools/build_engine.sh check; tools/check_apk.sh PNU-VR.apk      # APK 와 같은 배포용 엔진으로 켜 보기. 통과해야 내보낸다
```

## 좌표
- 원점 lon 129.0795, lat 35.2335 (횡메르카토르, m). Blender: x=동, y=북, z=위. Godot: x=동, y=위, z=-북.
- 자세히 만든 범위 X -560..560, Y -440..560. 그 밖은 `far.py` 의 간단한 먼 풍경.
- `bake_ext.readbin(f)` 는 export 메시를 블렌더 축으로 되돌려 읽는다. export 메시는 면 순서가 뒤집혀 있다.
- 뒤집힌 변환(행렬식 음수)을 인스턴스에 쓰면 안쪽 면이 보인다. 180도 돌려서 쓴다.

## 조명
- 해: 방위 138도, 고도 46도. 밝기 단위는 E/pi. SUNL (2.05, 1.9065, 1.681), 하늘은 Poly Haven puresky.
- 야외 라이트맵 RGBA: RGB = sqrt(간접광 / 1.5), A = 해가 보이는 정도. 바닥은 위에서 찍은 직교 그림, 외벽은 한 칸 16텍셀 아틀라스(4096x4096).
- 외벽을 구울 때 굽는 판 자체는 모든 광선에서 숨긴다(겹친 판끼리 가려 까만 점이 생긴다).
- 벽 앞에 붙은 띠, 기둥, 간판은 바로 뒤 벽의 빛을 빌려 쓴다. 그런데 그 벽 조각은 그 물건에 가려 까맣게 구워지므로 `lmpack.fac` 의 `unhide` 가 둘레 빛으로 메운다. 빼먹으면 현관 기둥과 간판에 까만 얼룩이 생긴다.
- 처마나 필로티 밑 소품은 하늘이 안 보여 새까매지므로 `oplace.shade` 가 발밑 바닥의 구운 빛만큼 최소 밝기를 준다.
- 실내: 방 모듈마다 라이트맵, 가구는 정점 밝기, 복도와 문은 셰이더에서 등 간격으로 계산.
- 계단(`stair1*`)은 위아래 층 모듈과 관통하는 창을 실제로 쌓아 놓고 굽는다(`roombake.stack`). `pack` 이 층 경계의 남은 차이를 1.2 m 에 걸쳐 맞춘다(`stitch`).
- 가구에 가려 까맣게 구워진 벽 조각은 `roombake.unhide` 가 가까운 보이는 조각 밝기로 메운다(방을 늘여 쓰는 건물에서 물건 옆으로 삐져나오지 않게).
- 바닥과 외벽 라이트맵은 둘로 나눠 담는다(`lmpack.split`): `ground_l`, `fac_l`(밝기 제곱근 + 햇빛, ASTC 8x8)과 `ground_c`, `fac_c`(빛의 색 / 밝기 / 2, 4분의 1 크기, ASTC 4x4). 외벽만 해도 8 MB 가 준다.
- 노출: 실내 1.7, 지하차도 1.35. 야외는 `lmpack.expo()` 가 만든 4 m 격자 밝기에 맞춰 서 있는 곳과 바라보는 쪽 6·12·22 m 앞을 보고 적응한다(`stream.gd` 의 `eye()`).
- 땅속(지하주차장, 차 입구 굴, 계단실)은 빛을 UV2.x 에 정점마다 담는다(0 이면 바닥 라이트맵을 쓴다). `parkbake.py` 가 정점마다 1 cm 네모 하나를 구워 채우고, 주차장 바닥과 천장은 그림(`park_l`, `park_c`)으로 따로 굽는다.
- 소품이나 덤불 몇 개만 바뀌었으면 그 자리만 다시 굽는다: `bake_ext.py patch 1 48 x0 y0 x1 y1`(1분 반) → `cache/lm_patch_at.json` 에 `[[x, y, 반지름], ..]` → `lmpack.py patch` → `plantexp.py`.
- Compatibility 렌더러는 ALBEDO 를 sRGB 로 다룬다. `tone.gdshaderinc` 의 `tonemap()` 이 마지막에 변환한다.

## 땅
- 구획 순서와 모양은 `layout.py`. 캠퍼스 밖에서 동네 건물이 9 m 안에 없는 'block'(콘크리트 마당)은 `infill.wild` 가 숲이나 풀밭으로 바꾸고, `plant.py` 가 나무를 따로 뽑아 더한다(기존 나무 자리는 그대로).
- `ground.spikes` 가 길을 파고드는 30 cm 아래 가시와 구획 사이의 가는 포장 띠를 이웃에 넘긴다. 남겨 두면 연석이 길을 가로지르거나 흙길 가장자리에 흰 선이 생긴다.
- 먼 땅(`far.py`)은 건물에서 26 m 안만 시가지로 칠한다.
- `ground.splat`: 잔디·마른 풀·숲·흙은 경계선 없이 정점마다 섞는다. `ground.skirts`: 높이가 다른 구획이 만나는 자리에는 옆면을 세운다(없으면 땅 밑이 비쳐 흰 선으로 보인다).
- 계단(`ground.flights`, `stairs`): 꺾이는 곳에서 끊고 평평한 참을 넣는다. 지그재그 계단은 폭 2.4 m, 나머지는 4 m.
- 나무를 다시 심으면(`plant.py`) 벽 조명과 어긋난다. 길을 고친 뒤에는 `plant.py clear` 로 길 가운데 선 나무만 옮기고 높이를 맞춘다.
- 대운동장은 `stad.py`: 지도의 운동장 윤곽(179.5 x 87.8 m)이 표준 400 m 트랙의 바깥 가장자리라서, 그 안에 6레인 트랙과 잔디를 넣고 서쪽에 관람석(`ground.stands`)과 본부석 지붕(`outprop.stroof`)을 세운다.
- 건물 벽이 찻길에 바로 붙은 곳에는 1.6 m 보도를 끼운다(`layout.py`). 노란 중앙선은 건물에서 2.4 m 안에는 긋지 않는다(`oplace.py`).
- 길바닥 글자(천천히, 30)는 제 차로에 길 방향으로만 쓴다(`oplace.words`): 교차로 안, 횡단보도 위, 다른 글자와 겹치는 자리는 뺀다.
- `oplace.py` 는 소품 배치표와 노면 표시를 함께 만든다. 다시 돌렸으면 `tools/run.sh oplace` 와 `tools/run.sh mesh mark` 를 둘 다 불러온다(땅을 바꿨을 때도 노면 표시가 땅에 붙어 있으므로 같다).
- 지도에 다리로 적혀 있지만 땅에서 떨어지지 않는 길 하나(-257, -130)는 `common.flags` 에서 보통 길로 바꾼다.

## 광장, 정원, 상징물
- `plaza.py`: 넉넉한터. 2016년 전경 사진 두 장에서 카메라 위치를 풀어(`solve`) 광장 두 좌표계 `P(a,b)`(운동장), `Q(s,t)`(아랫길)를 정하고, 땅 높이(`fix`), 구획(`regions`), 계단·담·난간(`build`)을 만든다.
- `landmark.py`: 무지개문, 웅비의 탑, 문창대, 민주언덕, 예원정, 새벽뜰, 진리의 뜰, 미리내 골짜기의 자리와 땅. `court.py`: 테니스장과 철골주차장 앞길(좌표 `(s, t)`).
- `terrain.height` 는 원래 지형에 `plaza.fix`, `landmark.fix` 를 차례로 씌운 값. 문 앞 1.6 m 의 땅이 1층 높이를 정하므로, 땅을 고치면 `facade.py` 부터 다시 돌린다.
- `monu.py`: 상징물과 정원 소품의 모양. `monuset.py`: 그것들과 새 나무를 놓는 곳. `monuset.zones` 안의 옛 나무는 `plant.py clear` 가 걷어 낸다(처음 심은 상태는 `cache/plants0.npz`).
- 구획 종류 `pz_*`, `gd_*` 는 `ground.PZ` 에 질감과 색을 적는다.
- `park.py`: 넉넉한터 지하주차장(204). 윤곽, 기둥, 칸 285개, 등, 차 자리와 차 입구 굴 셋(`CORR`), 계단실 둘(`ST`). 앱에서는 `park.gd` 가 켜고 끄고, 안 그릴 때는 굴 끝을 검은 판(`plug`)으로 막는다. 차 모양은 `cars.py`(번호판은 셰이더가 차마다 다른 숫자로 그린다).
- 흐르는 물: `terrain.channel(구획)` 이 길쭉한 물 구획에서 물길 가운데 선과 바닥 높이를 만든다. 땅을 따라 내려가고 깊이 0.75 m. 넓적한 못은 가장 낮은 둑에 맞춘 평평한 물이다.
- 승강기탑 계단: `monu.LT` 의 치수를 `nav.py` 가 `tow` 로 넘기고 `walk.gd` 의 `tower()` 가 발 높이를 계산한다.

## 외벽
- 벽 = 층 x 칸(약 4 m) 격자. 칸 모듈 610종을 MultiMesh 로 놓는다(가까이). 멀리서는 평면 + 구운 칸 그림(`baytex.py`). GLES3 가 보장하는 배열은 256장까지라서 그림 한 장에 모듈 넷을 넣는다(`fac1.gdshader`).
- 건물마다 다른 값은 `btable.py`(공식 번호, 이름, 쓰임새, 층수, 층고, 양식), 외벽 양식은 `styles.py`, 양식을 칸 모듈로 바꾸는 일은 `kit.py`, 그 건물에만 있는 모양(둥근 로비, 글자, 캐노피, 옥상)은 `parts.py` 의 `p<건물 번호>()`. `styles.py` 나 `kit.py` 를 고치면 `kit.py` 를 먼저 돌리고 `facade.py` 를 돌린다.
- 지도와 달라진 건물(없어진 것, 새로 지은 것)은 `changes.py`. 준공 연도(`btable.YEAR`)가 실내 마감을 정한다.
- 인스턴스 값: (라이트맵 x/4, y/4, 방 번호, 난수). 난수에 2048 을 더하면 2.6 m 모듈. 방 번호 = 종류 + 16 x 칸 순서 + 64 x (칸 수 - 1).
- 옆 날개에 절반 넘게 가린 칸은 놓지 않는다. 그 자리에 남는 자투리와 통로로 비운 칸의 나머지는 `slots.gaps` 가 찾아 `kit.piece` 민벽으로 막는다(`b.fx`, 바깥 면만).
- 유리: 환경 반사 + 창 너머 방 그림(`winview.py` 가 실제 방 모듈을 창밖에서 찍는다, 19장). 가까운 메시와 먼 메시가 같은 난수를 써서 불 켜진 창이 바뀌지 않는다.
- 정점 색: r = 층 A, g = 층 B, b = 섞는 비율, a = 팔레트. 외벽에서 r = 255 는 유리.

## 내부
- 윤곽 → 직사각형 날개 → 복도 → 방 자리(칸 단위) → 모듈 배치. `rooms.py`(방), `halls.py`(로비·강당·열람실 같은 큰 공간), `inter.py`(배치).
- `inter.json`: 건물마다 층별 `rooms, doors, halls, ext(바깥문), seg(복도), comp, mesh, g`, 계단, 엘리베이터. `inter.dat` 는 행마다 float 16개.
- 문 종류 0 외짝, 1 두짝, 2 유리, 3 바깥문. 계단은 오른쪽(x > 2)으로 올라간다.
- 실내 셰이더 값의 자세한 꾸러미 방식은 `inter.py` 와 `int_body.gdshaderinc` 머리말 참고. MultiMesh 사용자 값은 half float 이라 정수는 2048 까지만 정확하다.

## 다리, 터널, 필로티
- Overture 의 `road_flags` 는 도로의 일부 구간(`between`)에만 붙는다. `common.load('segment')` 가 구간대로 잘라서 돌려준다.
- `terrain.under(g, p)`: 건물을 뚫는 통로가 아닌 진짜 지하 구간. 땅 위에 그리지 않고 `layout` 의 `tun`(터널 선)과 `ramps`(경사로)로 간다. 모양은 `ground.underpass()`.
- 건물을 뚫고 지나가는 길: `plan.manual()` 에서 그 날개를 `pas` 로 나눈다. `slots.py` 가 땅 높이를 보고 비울 층(`vf`)을 정하고, 통로 쪽 벽 칸과 계단·문을 새로 만든다. 천장·보·기둥은 `facade.pilotis()`. `b.gpoly` 는 땅에 닿는 윤곽(통로 제외).
- 층이 둘인 자리(다리 위아래, 지하차도와 잔디): `gridz` 의 `bz` 가 두 번째 높이. `walk.gd` 의 `ground(q, near)` 가 지금 발 높이와 가까운 쪽을 고른다. `low` 는 지하차도 안이라는 뜻.

## 앱
- `main.gd` 시작과 로딩(셰이더를 화면 한 장에 하나씩 준비). 새 재질을 만들면 `warm()` 목록에 넣어야 한다.
- `walk.gd` 걷기(야외 높이 격자, 실내 층·계단, 엘리베이터), `player.gd` 손과 조작, `stream.gd` 거리별 켜고 끄기·자동문·승강기·노출, `interior.gd` 실내, `world.gd` 야외.
- 컨트롤러 자세 이름: 엔진이 동작 이름 `grip_pose`, `aim_pose` 를 트래커에서는 `grip`, `aim` 으로 바꿔 부른다. `XRController3D.pose` 에는 `grip`, `aim` 을 써야 잡힌다.
- 조작 표 `openxr_action_map.tres` 는 `tools/actionmap.py` 가 만든다. 앱이 쓰는 동작 9개만 넣는다. 헤드셋이 모르는 경로가 하나라도 있으면 그 컨트롤러의 표 전체가 거절당할 수 있다.
- 메뉴 판은 깊이 검사 없이 투명 차례에 그린다. 손과 레이저(`ctl.gdshader`)도 투명 차례에 더 늦게 그려야 판 앞에 보인다.
- 프레임이 늦어지면 `quality()` 가 다섯 단계로 보이는 거리와 화면 해상도를 낮춘다. 여유가 생기면 다시 올리는데, 내릴 때마다 다시 올리기까지의 시간이 길어져서 오르내림이 반복되지 않는다.
- 해상도를 바꾸면 헤드셋 화면 버퍼를 새로 만든다. 원래 엔진은 이때 옛 깊이 버퍼를 놓아 주지 않아 바꿀 때마다 100 MB 넘게 샌다. `tools/engine.patch` 의 `render_targets_forget_texture` 가 막는다.

## 시험
- `godot --headless --xr-mode off --path godot --script res://tools/walktest.gd`: 바깥문, 계단, 방문을 전부 걸어서 지나가 본다(`-- map` 을 붙이면 못 닿는 칸 그림).
- `blender/ways.py 길.json` 다음 `godot/tools/outwalk.gd -- 길.json`: 지도의 모든 길과 계단을 양쪽으로 걸어 본다. 건물을 뚫는 길 (9.7, 346.3), (-225, 491), (46, -219)과 말뚝이 선 (442, -206)은 막힘으로 나오는 게 정상.
- `blender/parkways.py 길.json` 다음 `godot/tools/parkwalk.gd -- 길.json`: 지하주차장 입구 다섯 곳으로 걸어 내려갔다가 올라온다.
- `blender/qa_out.py 20000 100 1`: 야외 바닥의 구멍 찾기. 끝에 `하늘` 을 붙이면 하늘이 비치는 곳만, `벽` 을 붙이면 외벽에 뚫린 틈을 찾는다.
- `godot/tools/sim.gd`: 헤드셋 없이 진짜 앱을 돌려 걷고, 누르고, 사진을 찍는다.
- `godot/tools/boottest.gd`: 로딩 단계별 시간. `blender/qa.py`: 벽 틈 검사(동시에 두 개 돌리지 말 것).
- `godot/tools/xrtest.gd`: 가짜 헤드셋(Monado `monado-service`, `SIMULATED_ENABLE=1`)에서 진짜 앱을 XR 모드로 돌려 두 눈 화면을 찍는다.
  `REMOTE=1 tools/dev/xrtest.sh "rin;btn r a .3;aimpx 1450 178;trig r .3;state"` 처럼 쓰면 Monado 의 remote 드라이버로 버튼, 스틱, 겨누기, 머리 움직임까지 진짜 입력으로 넣는다.
- 엔진 편집기로만 시험하지 말 것. 배포용 엔진은 스크립트 오류를 아무 말 없이 넘기고 옛 함수도 없다. 내보낼 때마다 `tools/check_apk.sh` 를 돌린다.
- `tools/build_apk.sh` 는 나온 APK 를 `tools/pack_apk.py` 로 다시 묶는다(이미 압축된 자료는 그대로 담아 빨리 읽히게, 엔진 라이브러리는 zopfli 로 더 작게). 깃허브 한도(100 MiB)를 넘으면 경고한다.
- APK 확인: `unzip PNU-VR.apk 'assets/*'` 로 꺼낸 폴더를 `godot --path assets` 로 돌리면 빠진 파일이 없는지 볼 수 있다.
