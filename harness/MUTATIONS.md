# 일부러 깨 보기 (뮤테이션) — 테스트가 버그를 잡는지

앱 코드에 버그를 하나씩 넣고 → 해당 테스트를 돌리고 → `git show HEAD:<파일> > <파일>`로 되돌린다. 끝나면 `git status`에 앱 코드 변경이 없어야 한다.
결과: 2026-12-10, Wagtail 2.16.3(원본 `.venv`), **10개 모두 FAIL로 잡힘**. 되돌린 뒤 앱 코드 변경 없음.

| ID | 파일 | 넣은 버그 | 잡은 테스트 |
|---|---|---|---|
| M-00 | `bakerydemo/api.py` | images 엔드포인트 등록 지움 | `test_T_API_003_FUNC_001` |
| M-01 | `bakerydemo/blog/models.py` | 블로그 정렬 `-date_published` → `date_published` | `test_T_REG_ALL…`(`/blog/`) |
| M-02 | `bakerydemo/breads/models.py` | 쪽 크기 12 → 11 | `test_T_BREAD_004_FUNC_001`(12 · 13개) |
| M-03 | `bakerydemo/locations/models.py` | 여는 시각 `__lte` → `__lt` | `OpeningStatusTests`(정각 개점 2건) |
| M-04 | `bakerydemo/locations/models.py` | 요일 코드 B-7을 「고침」(TUE→TUES, THU→THUR) | `OpeningStatusTests` REG-001 · 002 — 원본 동작 변경을 잡는다 |
| M-05 | `templates/breads/bread_page.html` | 원산지를 대문자로 표시 | `test_T_REG_ALL…`(빵 상세 11개) |
| M-06 | `bakerydemo/search/views.py` | 검색에서 매장 빼기 | `test_T_REG_ALL…`(`/search/?q=Iceland`) |
| M-07 | `templates/base/form_page_landing.html` | 감사 문구를 고정 글자로 | `test_T_CONTACT_002_FUNC_001` |
| M-08 | `templates/tags/top_menu.html` | 메뉴 항목 role 바꿈 | `test_T_MENU_002_FUNC_001` |
| M-09 | `bakerydemo/base/models.py` | 문의 메일 보내기를 막음 | `test_T_CONTACT_004_FUNC_001` |

새 판에 올린 뒤에도 같은 목록을 다시 돌려, 테스트가 여전히 버그를 잡는지(테스트가 무뎌지지 않았는지) 본다.
