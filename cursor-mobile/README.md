# Cursor CUI

안드로이드 폰에서 [Cursor CLI](https://cursor.com/cli)(`agent` / `cursor-agent`)를 PC 없이 쓰는 앱입니다.
앱 안에 작은 Ubuntu 환경을 설치하고(루팅 불필요), 그 위에서 공식 CLI 를 실행합니다.

- 조건: 64비트 ARM 폰, Android 8 이상, 여유 공간 2GB 이상, Cursor 계정
- 첫 실행 때 기본 도구를 설치하고 cursor.com 에서 CLI 를 받습니다(약 170MB, 와이파이 권장).

## 쓰는 법

- **아래 입력창**: 한글은 여기에 쓰세요. 파란 버튼이 전송이고, 비어 있으면 Enter 입니다.
- **터미널을 탭**: 터미널에 직접 입력(영문). 링크를 탭하면 브라우저로 열립니다. 길게 누르면 복사, 두 손가락으로 글자 크기 조절.
- **키 줄**: Esc, ⇧Tab(모드 전환), Ctrl(다음 한 글자에만 적용), 방향키(길게 누르면 반복) 등
- **＋**: 프로젝트 폴더를 고르거나 Git 저장소를 복제해서 새 탭 열기
- **⋮**: 셸, 붙여넣기, API 키, 폰 저장소(`/sdcard`) 연결, CLI 업데이트, 초기화

로그인은 브라우저가 열리면 그대로 진행하면 됩니다. 잘 안 되면 Cursor 대시보드에서 만든 API 키를 ⋮ 메뉴에 넣으세요.
키는 앱 전용 저장소에 평문으로 보관됩니다.

## 잘 안 될 때

- **설치가 막힘**: Play 프로텍트 창에서 "세부정보 더보기 → 무시하고 설치"를 고르세요.
- **화면을 끄면 작업이 죽음** (`signal 9`): 안드로이드 12 이상이 앱의 하위 프로세스를 정리한 것입니다.
  개발자 옵션의 "하위 프로세스 제한 중지"(안드로이드 14 이상)를 켜고, 배터리 설정에서 이 앱을 "제한 없음"으로 바꾸세요.
- **앱을 지우면** 앱 안의 `workspace` 도 함께 지워집니다. 중요한 작업은 git 으로 push 해 두세요.

## 빌드

```bash
export ANDROID_HOME=...   # platform 35, build-tools 35, ndk 27.2.12479018
./build.sh                # app/build/outputs/apk/arm64/release/app-arm64-release.apk
./build.sh x64            # 에뮬레이터 시험용
```

`keystore.properties`(storeFile, storePassword, keyAlias, keyPassword)가 있으면 그 키로, 없으면 디버그 키로 서명합니다.
서명 키가 바뀌면 기존 앱을 지워야 설치되고, 그때 앱 안의 프로젝트도 지워집니다.

## 구조

- `app/` 화면(`MainActivity`), 백그라운드 유지(`SessionService`), 리눅스 설치·실행(`Linux`, `TarExtractor`), 리눅스 쪽 스크립트(`assets/guest/`)
- `terminal-emulator/`, `terminal-view/` Termux 터미널 라이브러리
- `native/`, `rootfs/` proot 빌드와 Ubuntu 이미지 준비

`targetSdk 28` 은 의도한 값입니다. 더 높이면 Android 가 앱 폴더에 설치된 프로그램의 실행을 막습니다.
그래서 Play 스토어에는 올릴 수 없고, 설치할 때 "이전 버전용 앱" 경고가 나올 수 있습니다.
