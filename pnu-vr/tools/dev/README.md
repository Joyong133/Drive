# 작업용 도구

만들면서 쓴 보조 스크립트입니다. 경로(`/home/user/work`, 임시 폴더)는 작업하던 컨테이너 기준이라 다른 곳에서는 고쳐 써야 합니다.

- `sim.sh "<명령>"`: 헤드셋 없이 앱을 띄워 걷고 사진 찍기 (`goto x y [z]; face 방위; walk x y 초; shot 이름; go 건물번호; stat; cost`)
- `tour.sh`, `itour.sh`, `otour.sh`: 건물 입구 / 실내 / 야외 길을 돌며 사진 찍기, `sheet2.py`, `sheet3.py`: 사진 모아 붙이기
- `xrtest.sh`: 가상 헤드셋(Monado)에서 두 눈 화면으로 시험
- `assemble.sh`(전체), `inasm.sh`(실내만), `groundall.sh`(바닥만): 구운 결과를 합쳐 앱에 넣기
- `bakeext.sh`(야외 전체), `bakeg.sh`(바닥만), `bakeq.sh`(방): 조명 굽기
