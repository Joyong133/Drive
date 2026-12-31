# 무한우주 (Endless Voyage)

메타 퀘스트 3용 네이티브 VR 우주여행 게임입니다. 설치 파일은 [`dist/EndlessVoyage.apk`](dist/EndlessVoyage.apk) (약 102MB, v1.2.0)이고, 인터넷 없이 돌아갑니다.

## 설치
1. 휴대폰 Meta Horizon 앱에서 퀘스트의 **개발자 모드**를 켭니다.
2. PC에 USB로 연결하고 헤드셋에서 "USB 디버깅 허용"을 누릅니다.
3. [SideQuest](https://sidequestvr.com)에 APK를 끌어다 놓거나 `adb install -r EndlessVoyage.apk`를 실행합니다.
4. 앱 목록의 **알 수 없는 출처**에서 "무한우주"를 실행합니다.

## 할 수 있는 것
- **실제 크기 태양계**: 행성, 위성, ISS가 오늘 날짜의 위치에 있습니다. 전부 착륙하거나 구름층에 들어갈 수 있습니다.
- **끝없는 은하**: 실제 별 14,631개와 자동 생성되는 별이 있고, 항성계마다 행성, 생물, 유적이 다릅니다. 블랙홀에 뛰어들면 다음 은하로 갑니다. 은하 개수에 끝이 없습니다.
- **비행**: 추력 레버와 조종간을 손으로 잡아 조종, 자동항법, 성간 점프, 대기권 진입, 자동 착륙
- **행성 표면**: 걷기, 제트팩, 호버바이크, 채굴, 생물 스캔, 유적 조사, 기지 건설(자동 수입)
- **채취**: 꽃, 열매, 버섯, 약초, 조개, 수정꽃, 서리꽃, 운석 조각 등을 손으로 뜯습니다. 채취물은 모두 22종이고 행성마다 나는 것이 다릅니다. 나무는 레이저로 베어 통나무를 얻고, 흙·물·산성 용액·용암은 병에 담고, 가스 행성에서는 날면서 수소를 모읍니다. 모은 것은 먹거나(빨리 달리기, 높이뛰기 등), 연료·음식·향수로 조합하거나, 팔거나, 동물에게 먹여 친구가 될 수 있습니다.
- **우주**: 유영, 소행성 채굴, 고장난 드론 퇴치, 정거장 라운지(거래, 의뢰, 함선 개조)
- **객실**: 무중력 장난감과 우주 고양이
- **살아 있는 세계**: 풀을 뜯고 고개를 돌려 쳐다보는 동물, 바람에 흔들리는 숲, 물거품이 밀려드는 물가, 정거장을 드나드는 셔틀과 화물선
- **무한 유람**: 메뉴에서 켜면 앉아서 별과 행성을 끝없이 구경합니다.

개조 단계와 의뢰에도 끝이 없고, 진행은 자동 저장됩니다.

## 조작
| | 조종석 | 걸을 때 | 유영 |
|---|---|---|---|
| 왼쪽 스틱 | 위아래 속도, 좌우 롤 | 이동 | 이동 |
| 오른쪽 스틱 | 기수 방향 | 회전 | 위아래 상승·하강, 좌우 회전 |
| 왼손 그립 / 오른손 그립 | 추력 레버 / 조종간 잡기 | 채취 (아래 참고) | 물건 잡기 |
| 트리거 | 하늘을 가리켜 목표 지정, 조종간을 쥔 채 함선 레이저 | 오른손 채굴·나무 베기, 왼손 스캔 | 오른손 채굴, 왼손 스캔 |
| A | 화면에 뜨는 행동 (착륙, 도킹, 이륙) | 점프, 길게 누르면 제트팩 | 탑승 |
| B | 자동항법 | 호버바이크 | 스캔 |
| X / Y | 메뉴 / 일어서기 | 메뉴 / 탑승·조사 | 메뉴 / 탑승 |

채취
- 손을 대고 그립을 쥔 채 당기면 뜯깁니다. 멀리 있는 것은 가리키고 그립을 쥐면 손으로 날아옵니다.
- 놓으면 가방에 들어가고, 휘두르며 놓으면 던져집니다. 음식은 입으로 가져가면 먹고, 동물에게 내밀면 다가와 먹습니다.
- 발밑을 가리키고 그립을 쥐면 흙이나 물을 담습니다. 왼손 스캔을 하면 근처 채취물이 표시됩니다.
- 메뉴의 "화물·가방"에서 꺼내거나 먹고, "조합"에서 연료와 음식을 만듭니다.

맨손: 핀치가 트리거, 주먹이 그립입니다. 핀치한 채 손을 끌면 스틱이 되고, 왼손 손목을 보면 버튼이 나옵니다.

어지러우면 설정에서 "멀미 방지 시야 축소"를 강하게, 끊기면 "화질"을 성능으로 바꾸세요.

## 시험 범위
가상 헤드셋(Monado)에서 OpenXR 세션과 게임 진행을, PC 스테레오 렌더링으로 양안 화면을 확인했습니다. **실제 퀘스트 3 기기에서는 아직 시험하지 못했습니다.** 프레임 속도와 손 추적 감각은 기기에서 확인이 필요합니다.

## 빌드
Godot 4.6.3, OpenXR Vendors 5.1.0, JDK 17, Android SDK 36을 씁니다. `tools/setup.sh <도구 폴더>`가 Godot과 플러그인을 받고 빌드 명령을 알려 줍니다. `android_debug.keystore`는 공개된 표준 디버그 키라 스토어 배포에는 쓸 수 없습니다.

개발용 시험: `godot --xr-mode off res://tools/play.tscn -- /tmp/out cockpit --fresh` (시나리오 이름은 `tools/play.gd` 참고)

### 에셋 다시 만들기
모델은 대부분 코드로 만듭니다. `tools/build_*.py`가 형태를 만들고 Embree로 간접광을 구워 바이너리로 내보내면, `tools/raw2res.gd`가 `assets/mesh/*.res`로 바꿉니다.

| 스크립트 | 만드는 것 |
|---|---|
| `build_ship.py`, `build_props.py` | 나래호 안팎, 레버·버튼·장난감·로봇 |
| `build_lounge.py` | 정거장 라운지 |
| `build_world.py` | 정거장, ISS, 화물선, 셔틀, 드론, 호버바이크, 기지, 착륙선, 로버, 소행성 |
| `build_organic.py` | 관절 장갑, 멀티툴, 동물 9종 |
| `build_forage.py`, `build_audio.py` | 채취물과 통나무·그루터기, 효과음과 음악 |
| `build_nature.py`, `make_meshes.gd` | 스캔 소재로 지면·바위·잎 텍스처와 식물·바위 모델 |
| `build_hull.py`, `build_cloud.py` | 선체 질감과 표지, 구름 |

예: `pip install numpy pillow embreex scikit-image fast-simplification && python3 tools/build_world.py out.bin && godot --headless --xr-mode off --path . -s tools/raw2res.gd -- out.bin`

## 출처
- 행성 텍스처: [Solar System Scope](https://www.solarsystemscope.com/textures/) (CC BY 4.0), 게임용으로 크기와 형식을 바꿈
- 별 목록: [HYG Database](https://github.com/astronexus/HYG-Database) v4.1 (CC BY-SA 4.0), `assets/data/stars.bin`과 `star_names.json`도 같은 조건
- 별자리 선: [d3-celestial](https://github.com/ofrohn/d3-celestial) (BSD 3-Clause)
- 지면, 바위, 나무껍질, 잎, 화분 등 스캔 소재: [Poly Haven](https://polyhaven.com) (CC0)
- 글꼴: [Pretendard](https://github.com/orioncactus/pretendard) (SIL OFL 1.1)
- 엔진: [Godot](https://godotengine.org) (MIT), [Godot OpenXR Vendors](https://github.com/GodotVR/godot_openxr_vendors) (MIT)
- 효과음과 음악은 `tools/build_audio.py`로 직접 합성
