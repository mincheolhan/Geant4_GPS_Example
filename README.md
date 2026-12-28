# Geant4 GPS Example

Geant4 11.5.0의 `examples/extended/eventgenerator/exgps` 매크로 38개와, 각 매크로를 실행해 얻은 분포 그림을 보여주는 웹사이트입니다.

## GitHub Pages로 보기

1. 이 폴더 **안의 내용 전체**를 저장소 최상위에 올립니다(`index.html`이 저장소 첫 화면에 보여야 합니다).
2. 저장소의 Settings > Pages에서 Source를 "Deploy from a branch", Branch를 `main`, 폴더를 `/ (root)`로 정하고 저장합니다.
3. 잠시 뒤 <https://mincheolhan.github.io/Geant4_GPS_Example/>에서 열립니다.

내 컴퓨터에서는 `index.html`을 더블클릭하면 됩니다.

## 구성

| 경로 | 내용 |
|---|---|
| `index.html`, `ex1.html`~`ex38.html` | 웹페이지 |
| `macros/` | exgps 원본 매크로. `test23_fixed.mac`, `test27_fixed.mac`, `test36_fixed.mac`은 11.5.0에서 동작하도록 고친 것 |
| `plots/`, `img/` | 분포 그림과 목록용 작은 그림 |
| `tools/plotsite.py` | ROOT 파일에서 그림을 그리는 스크립트(exgps의 `plotfiles.py` 기반) |
| `tools/build_site.py` | HTML을 다시 만드는 스크립트. 설명 문구는 이 파일에서 고칩니다 |

## 라이선스

매크로는 Geant4 예제에서 가져왔습니다. This product includes software developed by Members of the Geant4 Collaboration (https://cern.ch/geant4). `LICENSE-Geant4.txt`를 참고하세요.
