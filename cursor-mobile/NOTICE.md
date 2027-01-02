# 사용한 오픈소스

| 구성 요소 | 라이선스 | 출처 |
|---|---|---|
| `terminal-emulator/`, `terminal-view/` | Apache-2.0 | [termux/termux-app](https://github.com/termux/termux-app) `e61a5bec9cb0a4b69476c35d08381a3ab94c6c4d` (`src/main` 원본 그대로, 빌드 파일만 새로 작성) |
| proot (`libproot.so`, `libprootloader.so`) | GPL-2.0-or-later | [termux/proot](https://github.com/termux/proot) `38186ea7fbdd3b2dafdac8c60d441b4933694109`, 빌드 방법은 `native/build-native.sh` |
| talloc 2.4.2 (proot 에 정적 링크) | LGPL-3.0-or-later | Ubuntu 소스 아카이브 |
| Ubuntu Base 24.04.5 와 추가 `.deb` | 패키지별 | `rootfs/fetch-assets.sh`, 설치 후 `/usr/share/doc/*/copyright` |

Cursor CLI 는 이 앱에 들어 있지 않습니다. 첫 실행 때 사용자의 폰이 cursor.com 에서 직접 받습니다.
이 앱은 비공식이며 Cursor(Anysphere)와 관계가 없습니다.
