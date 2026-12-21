# 문경 게시판 클린워치

문경시청의 공개 게시판을 주기적으로 확인해 광고성·유해 의심 게시글을 분류하는 모니터링 대시보드입니다.

## 대상 게시판
- [자유게시판](https://www.gbmg.go.kr/portal/bbs/list.do?mId=0304010000&ptIdx=23)
- [시민홍보게시판](https://www.gbmg.go.kr/portal/bbs/list.do?mId=0304020000&ptIdx=24)
- [유관기관소식](https://www.gbmg.go.kr/portal/bbs/list.do?mId=0301050000&ptIdx=70)

## 실행
- GitHub Actions가 3시간마다 수집합니다.
- Actions 탭에서 `Crawl Mungyeong public boards`를 선택하고 Run workflow를 누르면 수동 실행할 수 있습니다.
- 수집 결과는 `data.json`에 저장되며 GitHub Pages 대시보드가 이를 읽습니다.
- 로컬 실행: `pip install -r requirements.txt && python crawler.py`

## GitHub Pages 설정
저장소 Settings → Pages → Deploy from a branch → main / root를 선택하세요.

## 탐지 방식과 주의
키워드 규칙 기반의 1차 선별입니다. 점수는 위반 확정이나 불법성 판정이 아닙니다. 정상적인 채용·교육·기관 사업 안내도 키워드에 따라 오탐될 수 있으므로 원문 확인이 필요합니다. 작성자 이름·연락처 등 개인정보는 별도 필드로 수집하거나 표시하지 않습니다.

수집은 공개된 게시판의 접근 가능한 목록과 게시글만 대상으로 하며, 로그인·접근통제 우회 및 게시판에 대한 쓰기 작업은 하지 않습니다. 사이트 운영정책과 robots.txt, 요청 제한을 준수하고 서비스에 부담이 없도록 낮은 빈도로 실행하세요.
