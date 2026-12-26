# 부산대학교 VR 캠퍼스 (Meta Quest 3)

부산대학교 부산캠퍼스를 통째로 걸어 다니는 VR 앱입니다. 헤드셋 단독으로 실행되고, 인터넷이나 PC가 없어도 됩니다.
건물 100동 모두 문을 열고 들어가서 모든 층의 복도, 강의실, 연구실, 도서관, 기숙사, 화장실, 계단, 엘리베이터를 돌아볼 수 있습니다.

PC에서 앱을 돌려 찍은 화면입니다(보정 없음). 헤드셋에서는 해상도와 화질 단계에 따라 조금 다르게 보입니다.

| | |
| --- | --- |
| ![정문](docs/preview/gate.jpg) | ![무지개문](docs/preview/arch.jpg) |
| ![넉넉한터 시계탑](docs/preview/plaza.jpg) | ![대운동장](docs/preview/stadium.jpg) |
| ![새벽벌도서관](docs/preview/library.jpg) | ![열람실](docs/preview/reading.jpg) |
| ![중앙도서관 서가](docs/preview/stacks.jpg) | ![강의실](docs/preview/lecture.jpg) |
| ![실험실](docs/preview/lab.jpg) | ![기숙사](docs/preview/dorm.jpg) |

## 설치

1. 휴대폰 **Meta Horizon** 앱 → 헤드셋 설정 → **개발자 모드** 켜기 (Meta 개발자 계정 인증이 한 번 필요합니다)
2. 헤드셋을 USB로 PC에 연결하고, 헤드셋 안에 뜨는 **USB 디버깅 허용**을 누르기
3. APK 넣기. 둘 중 편한 방법으로 하면 됩니다.
   - [SideQuest](https://sidequestvr.com) 또는 Meta Quest Developer Hub에 `PNU-VR.apk`를 끌어다 놓기
   - 명령창에서 `adb install -r PNU-VR.apk`
4. 헤드셋의 앱 목록에서 **알 수 없는 출처** → **부산대 VR 캠퍼스** 실행

이 폴더의 [`PNU-VR.apk`](PNU-VR.apk)가 설치 파일입니다.
예전 버전이 깔려 있으면 그대로 덮어써도 됩니다. 처음 실행할 때만 그래픽을 준비하느라 로딩이 깁니다.
0.1과 1.1.0은 헤드셋에서 "캠퍼스를 짓고 있어요" 화면을 넘어가지 못했습니다. **1.1.1 이상을 쓰세요.**
불러오다가 멈추면 이제 그 화면에 버전과 이유가 글로 나옵니다.

## 조작

| 버튼 | 하는 일 |
| --- | --- |
| 왼쪽 스틱 | 걷기 (스틱을 누르거나 그립을 쥐면 뛰기) |
| 오른쪽 스틱 좌우 | 돌기 (30도씩, 설정에서 부드럽게로 바꿀 수 있음) |
| 오른쪽 스틱 앞으로 | 순간이동 (포물선으로 고르고 놓기) |
| A 또는 X | 지도와 설정 |
| 트리거 | 선택, 엘리베이터 버튼 누르기 |

문은 가까이 가면 저절로 열립니다. 엘리베이터는 앞에 서면 오고, 안에서 층 버튼을 누르면 움직입니다.
멀미가 나면 설정에서 **멀미 줄이기**를 켜고 순간이동을 쓰는 편이 낫습니다.
**화면 품질**은 자동이면 느려질 때 알아서 낮췄다가 여유가 생기면 다시 올립니다. 높음이나 낮음으로 고정할 수도 있습니다.

## 어디까지가 실제인가

**실제 자료로 만든 것**
- 건물의 위치와 바깥 윤곽, 길, 계단길, 운동장, 하천: OpenStreetMap과 Overture Maps
- 땅의 높낮이: Copernicus 30 m 지형 (산비탈 캠퍼스의 높이 차이가 그대로 들어 있습니다)
- 건물 이름: 지도에 적힌 이름

**추정으로 채운 것**
- 건물 안의 방 배치. 실제 도면이 공개되어 있지 않아서, 건물 윤곽과 쓰임새에 맞춰 만든 배치입니다.
- 많은 건물의 층수, 외벽 재료, 창문 모양
- 정문 기둥, 무지개문, 넉넉한터 시계탑의 세부 모양과 정확한 자리
- 대운동장의 관람석, 본부석 지붕, 전광판 (트랙과 운동장의 자리와 크기는 지도에 맞췄습니다)
- 찻길에 바로 붙은 건물 벽을 따라 놓은 좁은 보도
- 인문관 아래 통로의 기둥과 천장, 넉넉한터 지하차도의 경사로와 벽, 조명 (지나가는 길의 자리는 지도 그대로입니다)
- 야외 계단의 참과 난간, 캠퍼스 뒤 산비탈의 숲과 풀밭 (지도에 비어 있는 땅은 숲으로 채웠습니다)
- 캠퍼스 밖 동네의 건물 4,771동과 가게 간판 (간판 이름은 모두 지어낸 것입니다)

실제와 다른 곳을 사진이나 설명으로 알려주면 그 건물부터 고칠 수 있습니다.

## 블렌더 파일

- `blend/campus.blend`: 캠퍼스 야외 전체 (땅, 건물 겉, 나무, 소품, 동네, 하늘, 카메라)
- `blend/library_inside.blend`: 새벽벌도서관 한 동을 안까지 (모든 층의 방, 계단, 가구, 문)

블렌더 5.x로 열면 됩니다. 질감이 안에 들어 있어서 파일 하나만 있으면 됩니다.
다른 건물의 안쪽 파일이 필요하면 `blender/blend.py inside <건물 번호>`로 만들 수 있습니다.

## 다시 만들기

모델, 조명, 배치는 전부 `blender/`의 파이썬 스크립트가 블렌더(bpy)로 만들고, `godot/` 프로젝트가 그 결과를 읽어 앱이 됩니다.
순서와 설계는 [`docs/DESIGN.md`](docs/DESIGN.md)에 있습니다.

## 출처와 이용 조건

- 지도 자료 © OpenStreetMap contributors, [ODbL](https://opendatacommons.org/licenses/odbl/). Overture Maps Foundation
- 지형: Copernicus DEM GLO-30 © DLR e.V. 2010-2014, © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA
- 질감, 하늘 사진, 일부 소품: [Poly Haven](https://polyhaven.com) (CC0)
- 글꼴: 나눔글꼴 (SIL Open Font License)
- 엔진: [Godot Engine](https://godotengine.org) 4.7.2 (MIT), 수정 내용은 `tools/engine.patch`
- 부산대학교가 만들거나 승인한 앱이 아닙니다.
