# 결정 기록

한 줄 = 날짜 · 결정 · 까닭. 판단이 바뀌면 줄을 지우지 말고 아래에 새 줄을 추가한다.

- 2026-12-10 · modeladmin은 `wagtail-modeladmin` 패키지로 그대로 옮긴다(내장 snippets 이관은 하지 않음) — 관리 화면은 범위 밖이고, 가장 작은 변경으로 앱만 뜨게 한다 (gap G-06)
- 2026-12-10 · ☰ 메뉴 JS(jQuery 1.12.4 · bootstrap.js 3.3.7)는 이번에 교체하지 않는다 — Python 판과 무관하며 별도 현대화로 남긴다 (G-33)
- 2026-12-10 · `requirements/production.txt`는 이번에 올리지 않고 기록만 한다 — 운영 배포는 범위 밖 (G-37)
- 2026-12-10 · 블로그 태그 화면의 글 순서는 원본 순서(트리 순서)를 기대값으로 고정한다 — 새 판에서 달라지면 그때 판단 (B-1)
- 2026-12-10 · 감시 기준(`harness/guard-baseline.json`)의 DB 해시는 **문의 제출 1건과 검색 기록이 이미 들어간 현재 DB**를 기준으로 한다 — 페이지 31 · 이미지 37에는 영향이 없다. 서버를 끈 뒤 DB를 복사해 올리기 전 기준(`..\bakerydemodb.before`)을 만들 때 해시가 같은지 확인한다
- 2026-12-10 · 권한 파일을 보강했다(Bash 쓰기 우회 · git 되돌리기 · .venv pip · curl 파일 저장 · 삭제/이동 deny 추가) — 점검에서 찾은 구멍 H-1~H-16 중 H-2~H-6, H-8~H-12를 규칙으로, 나머지는 `check_guard.py`로 사후 감시. 기대값(`tests/expected`)은 기준점 태그 전까지 ask, 태그 뒤 deny로 바꾼다
- 2026-12-10 · 테스트 작성에 공개 스킬 `tdd`를 쓴다. 경계(seam)는 S1 공개 화면 · S2 API · S3 시각 · S4 메일로 확정 — DB 직접 확인은 하지 않고(검색어 기록 · 문의 저장 · 실제 DB 개수는 테스트 밖), 개수는 API로 본다 (`harness/MAP.md`)
- 2026-12-10 · B-7(화 · 목 항상 closed)은 고치지 않고 원본 동작으로 고정한다 — 이번 범위는 판 올리기이고 기능을 그대로 지키는 것이 목표
- 2026-12-10 · 테스트 데이터는 원본 데이터 파일을 **지금 판에 없는 모델 · 필드는 건너뛰고** 불러온다 — 새 판에서도 테스트 시작이 깨지지 않게. 건너뛴 내용은 `tests/base.py`의 LOAD_REPORT
- 2026-12-10 · 404 화면은 상태 코드만 비교한다 — 원본 저장본이 개발 설정(DEBUG=True)의 디버그 화면이라 글자 비교가 안 됨
- 2026-12-10 · 목표 판은 Wagtail 8.1.1 · Django 6.1.4 · Python 3.12.16 (`.venv312`) — Wagtail 8.1이 지원하는 Django 최신판. `pip check` 통과
- 2026-12-10 · `wagtailfontawesome` 패키지를 빼고 공개 화면이 쓰던 `{% fontawesome_css %}` 태그와 정적 파일만 앱 안으로 옮긴다(`base/templatetags/wagtailfontawesome.py`, `static/wagtailfontawesome/`, MIT · OFL 라이선스 동봉) — 1.1.4가 8.1에서 import되지 않음(`wagtail.core` · `pkg_resources`). 화면 HTML 출력은 원본과 같다. Django 6의 `format_html` 인자 없는 호출 금지에 맞춰 인자 방식으로 고침
- 2026-12-10 · 새 migration 2개(`base/0007`, `blog/0004`)는 필드 정의만 바꾸는 AlterField — 데이터 변경 없음
- 2026-12-10 · 개발 설정의 `EMAIL_BACKEND`를 `MAILERS`(같은 콘솔 백엔드)로 바꿨다 — Django 6.1 지원 중단 경고 제거. `production.py`는 범위 밖이라 그대로(경고 남음)
- 2026-12-10 · 남긴 경고: Wagtail 내부(`wagtail/images/models.py:602`)의 ResourceWarning — 라이브러리 안쪽이라 우리 코드로 고칠 수 없음. 지원 중단 경고(Deprecation)는 0
- 2026-12-10 · 테스트 데이터 불러오기에 **예전 데이터 형식 변환**을 더했다(`tests/base.py` `_upgrade_fields`): GroupPagePermission `permission_type` → `permission`(Wagtail migration 0086과 같은 대응표), Page `locale` → 기본 언어. 실제 DB에서는 Wagtail migration이 같은 일을 한다. 기대값은 그대로
- 2026-12-10 · 실제 DB `migrate` 중 Django 6.1의 「모델 이름 변경 후 권한 이름 바꾸기」가 4건 충돌(`*_pagerevision` vs 이미 생긴 `*_revision`)로 오류를 냈다 — migration은 모두 적용됨. 옛 권한 4개(id 145~148)는 그룹 · 유저 어디에도 연결되지 않아 그대로 둔다(관리 화면 범위)
- 2026-12-10 · 검색어 기록(검색어 7 · 일별 횟수 7)을 `..\bakerydemodb.before`에서 새 테이블(`wagtailsearchpromotions_*`)로 옮겼다 — Wagtail 6.0부터 복사 migration(`0004_copy_queries`)이 비어 있어 2.16→8.1 한 번에 올리면 빠진다. Wagtail 5가 하던 복사와 같은 내용
- 2026-12-10 · 실제 DB에서 `update_index`를 다시 돌렸다 — 8.1 검색 색인 구조(0009 · 0010) 반영
- 2026-12-10 · **기대값 1건 정정(사용자 승인)**: `tests/expected/screens.json`의 `/search/?q=bread`에서 「Bread Bagel」을 뺐다 — 원본 2.16의 검색 버그(색인 항목을 모델 종류 없이 번호로만 맞춤: 이미지 #39 「Rye Bread」 때문에 페이지 #39 「Bagel」이 섞임, 원본 DB `wagtailsearch_indexentry`로 확인)를 8.1이 고친 결과. Bagel 페이지 자체에는 'bread'가 없다. `notes/before/`는 원본 그대로 둔다
- 2026-12-10 · `requirements/base.txt`를 목표 판으로 올렸다(사용자 승인): Django 6.1 · wagtail 8.1 · wagtail-modeladmin 2.5 · django-debug-toolbar 9, `wagtailfontawesome` 제거
- 2026-12-10 · 감시 기준(`harness/guard-baseline.json`)을 올린 뒤 상태로 다시 잡았다 — DB는 이관된 DB, 규칙 파일은 바뀐 CLAUDE.md 기준. 기대값 비교 기준 태그는 정정 커밋 뒤의 새 태그로 바꾼다
