# 기능 – 소스 – 테스트 매핑

기능 ID는 `notes/FEATURE_CHECKLIST.md`, 테스트는 `tests/`. 한 테스트가 여러 기능을, 한 기능을 여러 테스트가 지킬 수 있다(다대다).
테스트 실행: `<앱 Python> manage.py test tests` (전체 20개, 2.16.3에서 모두 통과 — 2026-12-10).
영향 범위 테스트 고르기: 바뀐 소스 파일 → 아래 「소스」 열에서 기능 → 「테스트」 열. 확정할 수 없으면 전체를 돌린다.

## 경계(seam) — `tdd` 스킬 기준, 2026-12-10 확정

| 경계 | 무엇으로 보나 | 파일 |
|---|---|---|
| S1 공개 화면 | 테스트 클라이언트 GET/POST, `<main>`의 보이는 글자(`tests/html_text.py`) | `tests/test_screens.py` |
| S2 외부 연동 API | `/api/v2/` JSON | `tests/test_api.py` |
| S3 시각 | `bakerydemo.locations.models.datetime.now`만 고정 | `tests/test_boundaries.py` |
| S4 메일 | Django 테스트 메일함 | `tests/test_boundaries.py` |

## 매핑

| 기능 | 소스(직접 · 간접) | 테스트 |
|---|---|---|
| F-MENU-001 홈 | `base/models.py` HomePage, `templates/base/home_page.html` | `ScreenTextTests.test_T_REG_ALL…`(`/`) |
| F-MENU-002 상단 메뉴 6개 | `templates/includes/header.html`, `templates/tags/top_menu.html`, `base/templatetags/navigation_tags.py` | `MenuTests.test_T_MENU_002_FUNC_001…` |
| F-MENU-003 ☰ 마크업 | `templates/includes/header.html`, `templates/base.html`, `static/js/*` | `MenuTests.test_T_MENU_003_FUNC_001…` (+ 브라우저 수동 C-9) |
| F-MENU-004 갤러리 · 소개 | `base/models.py` GalleryPage · StandardPage, `templates/base/*` | `test_T_REG_ALL…`(`/gallery/`, `/about/`) |
| F-MENU-005 404 | `templates/404.html`, `urls.py` | `test_T_REG_ALL…`(상태 코드만) |
| F-MENU-006 검색 상자 | `templates/includes/header.html`, `templates/search/search_box.html` | `MenuTests.test_T_MENU_006_FUNC_001…` |
| F-BLOG-001 목록 순서 · 날짜 형식 | `blog/models.py` BlogIndexPage.get_context, `templates/blog/blog_index_page.html`, `settings/base.py`(L10N) | `test_T_REG_ALL…`(`/blog/`) |
| F-BLOG-002 태그 목록 | `blog/models.py` get_child_tags · get_tags | `test_T_REG_ALL…`(`/blog/`) |
| F-BLOG-003 태그별 글 · 순서(B-1) | `blog/models.py` tag_archive · get_posts | `test_T_REG_ALL…`(`/blog/tags/*` 8개) |
| F-BLOG-004 없는 태그 | `blog/models.py` tag_archive, `templates/includes/messages.html` | `BlogTagTests.test_T_BLOG_004_FUNC_001…` |
| F-BLOG-005 글 상세 · 본문 | `blog/models.py` BlogPage, `base/blocks.py`, `templates/blog/blog_page.html`, `templates/blocks/*` | `test_T_REG_ALL…`(`/blog/<slug>/` 6개) |
| F-BREAD-001 목록 | `breads/models.py` BreadsIndexPage, `templates/breads/breads_index_page.html` | `test_T_REG_ALL…`(`/breads/`) |
| F-BREAD-002 원산지 · 종류 | `breads/models.py` BreadPage, `templates/breads/bread_page.html` | `test_T_REG_ALL…`(`/breads/<slug>/` 11개) |
| F-BREAD-004 쪽 나눔 경계 | `breads/models.py` paginate | `BreadPagingTests` 2개 |
| F-LOC-001 매장 목록 | `locations/models.py` LocationsIndexPage, `templates/locations/locations_index_page.html` | `test_T_REG_ALL…`(`/locations/`) |
| F-LOC-002 · 005 영업시간 · 좌표 | `locations/models.py` OperatingHours · get_context, `templates/locations/location_page.html` | `test_T_REG_ALL…`(`/locations/<slug>/` 6개) |
| F-LOC-003 · 004 영업 상태 · 경계 · B-7 | `locations/models.py` is_open, `locations/choices.py` | `OpeningStatusTests`(9가지 시각) |
| F-SEARCH-001~005 검색 결과 · 순서 · 매장 | `search/views.py`, `templates/search/search_results.html`, `settings/base.py` WAGTAILSEARCH_BACKENDS | `test_T_REG_ALL…`(`/search/?q=` 5개) |
| F-CONTACT-001 입력칸 | `base/models.py` FormPage · FormField, `templates/base/form_page.html` | `ContactFormTests.test_T_CONTACT_001…` |
| F-CONTACT-002 감사 화면 | `base/models.py` FormPage, `templates/base/form_page_landing.html` | `ContactFormTests.test_T_CONTACT_002…` |
| F-CONTACT-003 잘못된 제출 | 위와 같음 | `ContactFormTests.test_T_CONTACT_003…`(3가지) |
| F-CONTACT-004 메일 | `base/models.py` FormPage(AbstractEmailForm) | `ContactMailTests` 2개 |
| F-API-001 pages 목록 · 키 | `api.py`, `urls.py` | `PagesApiTests` 3개 |
| F-API-002 주소 필드 | `api.py`, DB Site 레코드(127.0.0.1:8000) | `test_T_API_002_FUNC_001…` |
| F-API-003 images · F-DATA-002 이미지 37 | `api.py` | `MediaApiTests.test_T_API_003…` |
| F-API-004 documents | `api.py` | `MediaApiTests.test_T_API_004…` |
| F-API-005 limit 상한 | `api.py` | `test_T_API_005_FUNC_001…` |
| F-DATA-001 페이지 30(+루트) · F-DATA-004 경로 · 제목 | `api.py`, 원본 데이터 | `PagesApiTests` 1 · 2 |

## 테스트하지 않는 것 (까닭)

| 기능 | 까닭 | 대신 |
|---|---|---|
| F-MENU-003 ☰ 실제 열림 | JS 동작이라 Django 테스트로 못 봄 | 브라우저 수동(CONTRACT C-9) |
| F-BREAD-003 빈 원산지 생략 | 원본 데이터에 해당 빵이 없음 | 필요하면 Factory로 추가 |
| F-SEARCH-006 검색 쪽 나눔 | 원본 데이터로 10건 넘는 검색어가 없음 | 필요하면 Factory로 추가 |
| F-SEARCH-007 검색어 기록 · 문의 DB 저장 | 유저에게 안 보이는 내부 부작용(`tdd`: DB 직접 확인 금지) | 보이는 결과(화면 · 메일)로 확인 |
| F-DATA-003/005 · 실제 DB 개수 | 테스트는 원본 데이터 파일로 돈다 | 올린 실제 DB는 CONTRACT C-5 명령으로 |
