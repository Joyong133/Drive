# 백등탑 (Hundred Lantern Spire)

Meta Quest용 VR 검술 액션 RPG입니다. 별 없는 바다에 솟은 탑을 1층부터 100층까지 오르며, 꺼진 큰 등불 백 개를 다시 켭니다.
"검 한 자루로 100층 탑을 오른다"는 장르의 재미를 바탕으로 했지만 세계관, 인물, 몬스터, 이름, 음악은 모두 새로 만든 것입니다. 특정 작품의 캐릭터나 자산은 쓰지 않았습니다.

## Quest에 설치하기

1. 휴대폰의 Meta Horizon 앱에서 헤드셋의 **개발자 모드**를 켭니다. (처음이면 개발자 등록이 필요합니다)
2. Quest를 USB로 PC에 연결하고, 헤드셋에 뜨는 "USB 디버깅 허용"을 누릅니다.
3. 둘 중 편한 방법으로 설치합니다.
   - **SideQuest**: `hundred-lantern-spire.apk` 파일을 창에 끌어다 놓습니다.
   - **adb**: `adb install -r hundred-lantern-spire.apk`
4. 헤드셋의 앱 목록에서 **출처를 알 수 없는 앱**을 고르고 **백등탑**을 실행합니다.

대상 기기는 Quest 2, Quest Pro, Quest 3, Quest 3S입니다. 필요한 권한은 진동뿐이고 인터넷은 쓰지 않습니다. 서서 하는 것을 권하며, 앉아서 할 때는 설정의 "키 보정"을 바꾸세요.

## 조작

| 동작 | Quest | PC (시험용) |
| --- | --- | --- |
| 베기 | 오른손을 실제로 휘두르기 | 마우스 왼쪽 |
| 점화술 | 오른손 방아쇠를 당겨 칼을 달군 뒤 벨 방향으로 휘두르기 | 왼쪽 버튼을 길게 누르기 |
| 등불 방패 | 왼손 방아쇠를 길게 | 마우스 오른쪽 |
| 불씨탄 | 왼손 방아쇠를 짧게 | Q |
| 받아치기 | 적이 빛날 때 칼이나 방패를 맞대기 | 같은 순간 방패 |
| 이동 / 회전 | 왼쪽 스틱 / 오른쪽 스틱 | WASD / 마우스 |
| 회피 | A | 스페이스 |
| 목표 보기 | B | Tab |
| 등유 마시기 (회복) | Y | R |
| 메뉴 | X 또는 메뉴 버튼 | Esc |
| 말 걸기, 패널 누르기 | 오른손 방아쇠 | E, 마우스 |

왼손잡이는 설정에서 검을 드는 손을 바꿀 수 있습니다. 칼날 각도, 회전 방식, 시야 좁히기, 화질, 난이도도 설정에 있습니다.

## 구성

| 층 | 구역 | 몬스터 | 층주 |
| --- | --- | --- | --- |
| 1–10 | 이끼 온실 | 이끼사냥개, 가시망울 | 쇠가위 정원사 |
| 11–20 | 소금 갱도 | 소금집게, 눈먼 광부 | 결정거인 |
| 21–30 | 잠긴 서고 | 먹물장어, 책갈피 망령 | 심해 사서 |
| 31–40 | 녹슨 풍차 들판 | 녹깃 달음새, 태엽 풍뎅이 | 돛날개 폭풍매 |
| 41–50 | 야광버섯 시장 | 버섯 난쟁이, 등불나방 | 균사 여왕 |
| 51–60 | 서리 종루 | 서리 파수병, 고드름 거미 | 종치기 거인 |
| 61–70 | 잿불 주물소 | 쇳물 장정, 잿불 도마뱀 | 용광로 용 |
| 71–80 | 거울 사막 | 유리전갈, 거울가면 | 유리비늘 대사 |
| 81–90 | 그림자 극장 | 꼭두각시 무사, 장막 짐승 | 그림자 지휘자 |
| 91–100 | 별바다 정상 | 별조각 파수, 공허 사슴 | 첫 번째 점등사 |

- 100개 층은 저마다 지형, 이름, 목표(소굴 비우기, 화로 켜기, 봉인 깨기, 불씨 지키기, 층주)와 층지기가 다릅니다.
- 몬스터는 30종입니다. 층주가 아닌 90개 층의 층지기는 15가지 특성(가시, 서리, 쌍둥이 등)을 섞어 받습니다.
- 검 12자루, 부적, 점화술 네 가지가 있고 마을에서 검을 벼릴 수 있습니다.
- 진행은 자동으로 저장됩니다.

## 직접 빌드하기

Godot 4.7.2, 같은 버전의 내보내기 템플릿, Android SDK(플랫폼 36, 빌드 도구 36.1.0), JDK 17 이상이 필요합니다.

```bash
cd lantern-spire
# 1) Meta용 OpenXR 플러그인 5.2.1을 game/addons 에 풉니다 (용량이 커서 저장소에는 넣지 않았습니다)
curl -LO https://github.com/GodotVR/godot_openxr_vendors/releases/download/5.2.1-stable/godotopenxrvendorsaddon.zip
unzip -q godotopenxrvendorsaddon.zip && cp -r asset/addons game/ && rm -r asset godotopenxrvendorsaddon.zip
# 2) 서명 키는 각자 만들어 환경 변수로 넘깁니다
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=... GODOT_ANDROID_KEYSTORE_RELEASE_USER=... GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=...
# 3) 내보내기
cd game && mkdir -p build && godot --headless --import && godot --headless --install-android-build-template --export-release Quest build/hundred-lantern-spire.apk
```

서명 키가 다르면 이미 설치된 앱 위에 덮어쓸 수 없습니다. 지우고 다시 설치해야 하며, 그때 저장도 지워집니다.

몬스터, 소품, 층, 음악은 `tools/`의 Python 스크립트가 만듭니다. `game/dev/`에는 시험 도구가 있습니다. 예를 들어 `godot --headless --path game --fixed-fps 30 -- bot floors=1,2,3`은 봇이 층을 실제로 플레이해서 깰 수 있는지 확인합니다.

## 출처

- 바위, 나무, 벽돌 같은 표면 텍스처와 하늘: [Poly Haven](https://polyhaven.com) (CC0)
- 글꼴: Pretendard, Gowun Batang (SIL Open Font License 1.1, 전문은 `game/assets/fonts/`)
- 엔진: Godot Engine (MIT), Godot OpenXR Vendors 플러그인 (MIT)
- 몬스터, 소품, 검, 지형, 음악, 효과음, 이야기: 이 프로젝트에서 새로 제작
