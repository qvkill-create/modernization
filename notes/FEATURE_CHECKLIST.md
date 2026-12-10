# 기능 중심 체크리스트 — bakerydemo (2022-04-11 원본, Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)

> 작성 기준: 2026-12-10, 원본 서버(`runserver 8040`)의 실제 응답과 소스를 직접 확인한 결과다.
> 이 문서는 **기능 명세**이며, 테스트 데이터 · 테스트 코드 · 소스 변경은 이 단계에서 하지 않는다.
> 범위: 유저 화면 + 외부 연동 API (`/admin/`은 제외, `notes\request.md`와 동일).
> 주의: 이 저장소에는 `CLAUDE.md`가 아직 없다. 아래 **ID 규칙을 임시 기준**으로 쓰고, 3부에서 `CLAUDE.md`로 옮긴다.

## 0. 규칙과 읽는 법

### 0.1 ID 규칙 (임시)

| 대상 | 형식 | 예 |
|---|---|---|
| 기능 | `F-{DOMAIN}-{NNN}` | `F-BLOG-002` |
| 테스트 (4부) | `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` | `T-BLOG-002-FUNC-001` |

- DOMAIN: `MENU` `BLOG` `BREAD` `LOC` `SEARCH` `CONTACT` `API` `DATA`
- TYPE: `FUNC`(기능) `REG`(회귀 · 기존 동작 고정) `INT`(기능 간 연계)
- ID는 저장소에서 유일하고, 삭제한 ID는 다시 쓰지 않는다. 파일 · 함수 이름이 바뀌어도 ID는 유지한다.
- 상태 표시: ✅ 실행으로 확인 · 🔎 코드만 확인 · ⚠️ 기존 버그 의심/미확인 (6장에 모음)

### 0.2 URL 기준

사이트 루트가 `/home/`이라 화면 주소에는 `/home`이 붙지 않는다. 예: 페이지 경로 `/home/blog/` → 주소 `/blog/`.

### 0.3 기능 한 칸 읽는 법

`입력 → 행동 → 기대 결과`가 한 줄이고, 기대 결과는 **지금 사이트가 실제로 내는 값**이다(특성 테스트). 관련 소스는 4부에서 기능–코드–테스트 매핑의 씨앗이 된다. 소스 경로는 `bakerydemo\` 아래.

---

## 1. 기능 목록

### 1.1 MENU — 메뉴 · 화면 이동

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-MENU-001 | 홈 표시 | `/` 열기 | 200, 제목 `Welcome to the Wagtail Bakery!` | `base/models.py` HomePage, `templates/base/home_page.html` | ✅ |
| F-MENU-002 | 상단 메뉴로 이동 | 메뉴 항목 클릭 | `/breads/` `/locations/` `/blog/` `/gallery/` 네 항목이 있고 모두 200 | `templates/includes/header.html`, `templates/tags/top_menu.html`, `base/templatetags/navigation_tags.py` | ✅ |
| F-MENU-003 | 좁은 화면 ☰ 메뉴 열기 | 창을 좁히고 ☰ 클릭 | 메뉴(`#main-navigation`)가 펼쳐지고, 다시 누르면 접힌다. 단추는 `data-toggle="collapse"` 속성에 의존 | `templates/includes/header.html:65,80`, `static/js/jquery-1.12.4.min.js`, `static/js/bootstrap.min.js` | ✅ (브라우저로 확인 필요 — 자동 테스트로는 JS 동작을 못 본다, 6장 R-2) |
| F-MENU-004 | 정보 · 갤러리 · 소개 화면 | `/gallery/` `/about/` 열기 | 모두 200 | `base/models.py` GalleryPage · StandardPage | ✅ |
| F-MENU-005 | 없는 주소 | `/nonexistent/` | 404 | `templates/404.html` | ✅ |
| F-MENU-006 | 사이트 검색 상자 노출 | 모든 화면 머리 | `<form action="/search" method="get">`, 입력 이름 `q` | `templates/includes/header.html:72`, `templates/search/search_box.html` | ✅ |

### 1.2 BLOG — 블로그

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-BLOG-001 | 글 목록 순서 | `/blog/` 열기 | 게시일 **내림차순** 6건: Great Icelandic Baking Show(2019-03-21) → Desserts with Benefits(02-24) → Bread and Circuses(02-14) → Joy of (Baking) Soda(02-08) → Greatest Thing Since Sliced Bread(02-02) → Tracking Wild Yeast(01-12) | `blog/models.py` BlogIndexPage.get_context, `templates/blog/blog_index_page.html` | ✅ |
| F-BLOG-002 | 태그 목록 표시 | `/blog/` 열기 | 태그 8개 이름순: baking, dessert, fermentation, fire, grain, sandwich, soda, yeast | `blog/models.py` get_child_tags / get_tags | ✅ |
| F-BLOG-003 | 태그로 거르기 | `/blog/tags/yeast/` | 200, 그 태그 글만 3건(Tracking Wild Yeast · Bread and Circuses · Joy of (Baking) Soda), 문구 `Viewing all blog posts by yeast` | `blog/models.py` tag_archive, get_posts | ✅ (순서는 ⚠️ B-1) |
| F-BLOG-004 | 없는 태그 | `/blog/tags/nope/` | 302 → `/blog/`, 안내 메시지 `There are no blog posts tagged with "nope"` | `blog/models.py` tag_archive, `templates/includes/messages.html` | ✅ (메시지 문구는 🔎) |
| F-BLOG-005 | 글 상세 | `/blog/wild-yeast/` | 200, 제목 · 게시일 · 저자 · 태그 표시 | `blog/models.py` BlogPage, `templates/blog/blog_page.html` | 🔎 (표시 항목은 템플릿 확인) |

### 1.3 BREAD — 빵

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-BREAD-001 | 빵 목록 | `/breads/` | 200, 빵 11개(Anadama … Bolani), 12개씩 쪽 나눔(지금은 한 쪽) | `breads/models.py` BreadsIndexPage, `templates/breads/breads_index_page.html` | ✅ |
| F-BREAD-002 | 빵 원산지 · 종류 표시 | 목록 / 상세 | 예: Anadama = United States (New England) · Yeast bread, Anpan = Japan · Sweet bun, Bagel = Polish/Ashkenazi Jewish · Yeast bread, Baguette = France · Yeast bread, Bammy = Jamaica · Flatbread, Bazin = Libya · Unleavened bread, Black bread = Scandinavia · Rye bread, Bolani = Afghanistan · Flatbread, Arepa = South America (Northern) · Cornbread. Appam = `India (Kerala)\nSri Lanka` · Varies widely, Bhakri = `India\nPakistan` · Unleavened Flatbread (원산지에 **줄바꿈 포함**) | `breads/models.py` BreadPage.origin · bread_type, `templates/breads/bread_page.html:32-41` | ✅ |
| F-BREAD-003 | 값이 없을 때 생략 | 원산지/종류가 빈 빵 | 해당 줄이 나오지 않는다(`{% if %}`) | `templates/breads/*.html` | 🔎 (원본 데이터엔 빈 빵이 없어 팩토리로 만들어야 확인 가능) |
| F-BREAD-004 | 쪽 나눔 경계 | `?page=` 값 | 숫자가 아니면 1쪽, 범위를 넘으면 마지막 쪽 | `breads/models.py` paginate | 🔎 |

### 1.4 LOC — 매장

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-LOC-001 | 매장 목록 | `/locations/` | 6곳 이름순: Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik, 각각 주소와 Map 링크 | `locations/models.py` LocationsIndexPage, `templates/locations/locations_index_page.html` | ✅ |
| F-LOC-002 | 영업시간 표시 | 매장 상세 | 요일별 시간. 예: Reykjavik = MON 09:00-18:00, TUES 09:00-20:00, WED 06:00-18:00, THUR 09:00-22:00, FRI 09:00-18:00, SAT 09:00-13:00, SUN 휴무(`-- - --`) | `locations/models.py` LocationOperatingHours, `templates/locations/location_page.html:43` | ✅ (값은 DB, 표시는 🔎) |
| F-LOC-003 | 영업 상태 문구 | 매장 상세 | 영업 중이면 `This location is currently open`, 아니면 `Sorry, this location is currently closed` | `locations/models.py` is_open, `location_page.html:22-26` | ✅ 지금 6곳 모두 closed. **현재 시각(서버 로컬, 시간대 무시)에 따라 바뀜** → 시간 고정 필요 (⚠️ B-2) |
| F-LOC-004 | 영업 상태 경계 | 시각 = 여는 시각 / 닫는 시각 | `opening_time <= 지금 <= closing_time`(양끝 포함)일 때만 open. 휴무일(시간 없음)은 항상 closed | `locations/models.py` is_open | 🔎 |
| F-LOC-005 | 지도 좌표 | 매장 상세 | `lat_long`을 `,`로 나눠 위도 · 경도로 표시 | `locations/models.py` get_context | 🔎 |

### 1.5 SEARCH — 검색

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-SEARCH-001 | 검색 결과(글 · 빵) | `/search/?q=bread` | 200, `You searched for “bread”`, 순서대로 Bagel · Black bread, 블로그 4건(Bread and Circuses · Great Icelandic Baking Show · Joy of (Baking) Soda · Greatest Thing Since Sliced Bread) | `search/views.py`, `templates/search/search_results.html` | ✅ |
| F-SEARCH-002 | 단일 결과 | `/search/?q=yeast` | Blog post: Tracking Wild Yeast **1건만** | 위와 같음 | ✅ |
| F-SEARCH-003 | 결과 없음 | `/search/?q=zzzzqq` | 200, `No results found` | 위와 같음 | ✅ |
| F-SEARCH-004 | 빈 검색어 | `/search/?q=` 또는 `q` 없음 | 200, 결과 0건 | `search/views.py` | ✅ (`q=`) |
| F-SEARCH-005 | 매장 검색 | 매장 본문 · 주소의 낱말 | 매장도 결과에 포함(코드가 LocationPage를 검색) | `search/views.py` | 🔎 ⚠️ 어떤 낱말이 걸리는지 미확인 |
| F-SEARCH-006 | 쪽 나눔 | `?page=` | 10건씩, 숫자 아님 → 1쪽, 범위 초과 → 마지막 쪽 | `search/views.py` | 🔎 (원본 데이터는 10건 이하) |
| F-SEARCH-007 | 검색어 기록 | 검색 실행 | `Query` 테이블에 검색어 · 조회 수 기록 (DB 부작용) | `search/views.py` Query.get / add_hit | 🔎 |

### 1.6 CONTACT — 문의

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-CONTACT-001 | 문의 화면 | `/contact-us/` | 200, 입력칸: subject · your_name · your_email · purpose(Comment/Question/Feedback) · body | `base/models.py` FormPage · FormField, `templates/base/form_page.html` | ✅ |
| F-CONTACT-002 | 정상 제출 → 감사 화면 | 모든 칸 정상 입력 후 POST | 200, `Thanks!` · `We've received your message and will get back to you shortly.` (제목은 `Contact Us`) | `base/models.py` FormPage, `templates/base/form_page_landing.html` | ✅ |
| F-CONTACT-003 | 잘못된 제출 | 빈 칸 · 잘못된 이메일 POST | 200으로 입력 화면이 다시 뜨고 오류 문구 표시, 감사 화면 아님 | 위와 같음 | ✅ (오류 문구 정확한 값은 🔎) |
| F-CONTACT-004 | 제출 저장 · 메일 | 정상 제출 | 제출 내용이 DB에 저장되고, 받는 사람 `us@example.com`으로 메일 발송(개발 설정은 콘솔 출력) | `base/models.py` FormPage(AbstractEmailForm), `settings/dev.py` EMAIL_BACKEND | 🔎 |

### 1.7 API — 외부 연동 API

| ID | 기능 | 입력 → 행동 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-API-001 | 페이지 목록 | `GET /api/v2/pages/` | 200, `meta.total_count` = **30**, `items` 기본 20건, 항목 키 `id` · `meta` · `title`. 첫 항목: id 60, type `base.HomePage`, slug `home`, locale `en`, 제목 `Welcome to the Wagtail Bakery!` | `api.py`, `urls.py` | ✅ |
| F-API-002 | 주소 필드 | 같은 응답 | `meta.detail_url` · `meta.html_url`이 **`http://127.0.0.1:8000/...`** (`BASE_URL` 설정 값이라 요청 주소와 다름) | `settings/dev.py:8` | ✅ ⚠️ B-3 |
| F-API-003 | 이미지 목록 | `GET /api/v2/images/` | 200, `total_count` = **37**, 항목에 `download_url` 등 | `api.py` | ✅ |
| F-API-004 | 문서 목록 | `GET /api/v2/documents/` | 200 (건수 미확인) | `api.py` | ⚠️ 미확인 |
| F-API-005 | 쪽 · 한도 · 필터 | `?limit=` `?offset=` `?type=` `?fields=` | Wagtail API 표준 동작. 경계: 한도 초과 요청은 오류(기본 최대 20 → `limit=50`은 400 오류로 추정 ⚠️) | `api.py` | ⚠️ 확인 필요 |

### 1.8 DATA — 데이터

| ID | 기능 | 확인 | 기대 결과 (현재 실제값) | 관련 소스 | 상태 |
|---|---|---|---|---|---|
| F-DATA-001 | 페이지 수 | DB의 Page 개수 | **31**(루트 1 + 30). 종류: Home 1 · BreadsIndex 1 · Bread 11 · LocationsIndex 1 · Location 6 · BlogIndex 1 · Blog 6 · Gallery 1 · Form 1 · Standard 1 | `bakerydemodb` | ✅ |
| F-DATA-002 | 이미지 수 | DB의 Image 개수 | **37** | `bakerydemodb` | ✅ |
| F-DATA-003 | 모두 공개 상태 | `live` | 31쪽 모두 `live = True` | `bakerydemodb` | ✅ |
| F-DATA-004 | 페이지 경로 · 제목 보존 | 경로(`url_path`) · 제목 | 위 목록의 경로와 제목이 그대로 | `bakerydemodb` | ✅ |
| F-DATA-005 | 마이그레이션 일치 | `makemigrations --check` | 빠진 마이그레이션이 없다 | 각 앱 `migrations/` | 🔎 (4부에서 실행) |

---

## 2. 기능 분류 (화면 · 역할 · 흐름)

| 화면 / 진입점 | 주소 | 역할 | 기능 ID |
|---|---|---|---|
| 홈 · 머리 · 메뉴 | `/` | 유저(익명) | F-MENU-001~006 |
| 블로그 목록 · 태그 · 상세 | `/blog/` `/blog/tags/<slug>/` `/blog/<slug>/` | 유저 | F-BLOG-001~005 |
| 빵 목록 · 상세 | `/breads/` `/breads/<slug>/` | 유저 | F-BREAD-001~004 |
| 매장 목록 · 상세 | `/locations/` `/locations/<slug>/` | 유저 | F-LOC-001~005 |
| 검색 | `/search/?q=` | 유저 | F-SEARCH-001~007 |
| 문의 | `/contact-us/` | 유저 | F-CONTACT-001~004 |
| 외부 연동 API | `/api/v2/pages/` `/images/` `/documents/` | 외부 시스템 | F-API-001~005 |
| DB 데이터 | — | 시스템 | F-DATA-001~005 |

권한: 이 범위의 모든 화면과 API는 **로그인 없이** 쓴다. 권한별 차이는 범위 밖(관리 화면)이라 검증하지 않는다. `/admin/`이 로그인 화면으로 가는지 정도만 부수 확인 대상(ID 부여 안 함).

---

## 3. 데이터 구축 흐름 (4부 Fixture · Factory로 확장)

모든 기능이 같은 네 단계를 따른다. **단계 이름은 고정**하고, 4부에서 각 단계를 Fixture/Factory/Parameterized의 자리로 쓴다.

1. **초기 상태** — 빈 테스트 DB + 사이트 루트(`/home/`) 한 개. (공통 Fixture)
2. **사전 데이터** — 아래 표의 의존 순서대로 생성. (도메인별 Factory)
3. **입력 구성** — URL · 쿼리 · POST 값. (Parameterized의 입력 열)
4. **기대 결과** — 원본 사이트가 실제로 낸 값을 그대로 적는다. (Parameterized의 기대 열)

### 3.1 데이터 의존 관계

```
Site/Root ─ HomePage ─┬─ BlogIndexPage ─ BlogPage ─┬─ Tag (ClusterTaggable)
                      │                            └─ People(저자) ─ Image
                      ├─ BreadsIndexPage ─ BreadPage ─┬─ Country(원산지)
                      │                               ├─ BreadType(종류)
                      │                               └─ BreadIngredient
                      ├─ LocationsIndexPage ─ LocationPage ─ LocationOperatingHours(요일×7)
                      ├─ GalleryPage ─ Image
                      ├─ FormPage ─ FormField(5개)
                      └─ StandardPage
Image ← 대부분 페이지의 대표 이미지(선택)
```

- 부모가 먼저 있어야 자식을 만들 수 있다(`parent_page_types` 제한: BlogPage는 BlogIndexPage 아래만 등).
- 공통으로 재사용할 묶음 후보: ① 사이트 + 홈 ② 인덱스 페이지 4종 ③ 이미지 1장 ④ 문의 폼과 필드 5개.

### 3.2 기능 → 필요한 사전 데이터

| 기능 | 필요한 데이터 | 비고 |
|---|---|---|
| F-MENU-* | 홈 + 인덱스 3종 + 갤러리 | 메뉴는 홈의 자식 중 "메뉴에 표시" 설정된 쪽을 따름(🔎 `show_in_menus` 확인 필요) |
| F-BLOG-001/002/003 | 블로그 글 ≥ 3건: 게시일 서로 다름, 태그 겹침(한 태그에 2건 이상, 태그 1건짜리도) | 원본 6건 · 8태그를 그대로 재현하는 것이 가장 단순 |
| F-BLOG-004 | 태그 없는 슬러그 | 데이터 불필요 |
| F-BREAD-002/003 | 빵 + Country + BreadType, **빈 값 변형 1건** | 줄바꿈 포함 원산지 1건 포함 |
| F-BREAD-004 | 빵 13건 이상(12개 경계) | 원본에 없음 → 팩토리로 생성 |
| F-LOC-002/003/004 | 매장 + 요일 7건 | 영업 상태는 **시각 고정**이 필수 |
| F-SEARCH-* | 제목·본문에 검색어가 든 글/빵/매장 | 검색 색인이 데이터 생성 시점에 만들어지는지 확인 필요(🔎) |
| F-CONTACT-* | FormPage + FormField 5개 | 원본 필드 · 필수 여부 그대로 |
| F-API-* / F-DATA-* | 원본 31쪽 · 37이미지 **전체** | 개수 자체가 기대값이라 부분 데이터로는 못 만든다 → 원본 DB(또는 fixture 덤프) 사용 |

> 판단 기준: 개수가 기대값인 기능(F-API · F-DATA)은 **원본 DB 사본**으로, 나머지는 **작은 팩토리 데이터**로 검증한다. 올리기 전 DB를 `..\bakerydemodb.before`로 복사해 두는 교안의 단계와 이어진다.

---

## 4. 검증 커버리지 설계

기능마다 입력을 여섯 갈래로 본다. 해당 없는 칸은 `—`.

| 기능 | 정상 | 경계 / 직전 · 직후 | 비정상 | 누락 | 상태 · 권한 | 선정 근거와 예 |
|---|---|---|---|---|---|---|
| F-BLOG-001 | 6건 | 게시일 같은 2건(순서 불명) / 게시일 없는 글(NULL) | — | 게시일 비어 있음 | 비공개 글 제외 | 정렬 기준이 `-date_published` 하나라 같은 날짜 · NULL이 위험. 예: 입력 `/blog/` → 기대 첫 항목 `The Great Icelandic Baking Show` |
| F-BLOG-003 | `yeast` → 3건 | 태그 글 1건(`soda`) / 2건(`fermentation`) | `nope` → 302 | `/blog/tags/` (슬러그 없음) → 302 | 비공개 글에 붙은 태그 | 건수 1 · 2 · 3 경계. 예: `soda` → Joy of (Baking) Soda만 |
| F-BREAD-004 | 11건 | **12건 / 13건**(쪽 경계) | `?page=abc` → 1쪽 | `?page` 없음 | — | 코드의 `Paginator(…, 12)` |
| F-LOC-004 | 영업시간 안 | **정확히 여는 시각 / 닫는 시각 / 1분 전 / 1분 후** | 시간 없는 요일 | `opening_time` 또는 `closing_time` NULL | 휴무 체크 + 시간 있음 | 예: Reykjavik 목요일 → 09:00:00 open, 08:59 closed, 22:00:00 open, 22:01 closed |
| F-SEARCH-001~004 | `bread` | 결과 10건 / 11건 | `q=<script>` 같은 특수문자 | `q=` · `q` 없음 | 비공개 글은 안 나옴 | 예: `q=yeast` → 1건 |
| F-CONTACT-002/003 | 모든 칸 정상 | `subject` 255자 / 256자 | 이메일 형식 오류, `purpose`가 목록 밖(`Other`) | 필수 칸 비움 | CSRF 토큰 없음 → 403 | 예: `purpose=Comment` 정상, `purpose=Other`는 오류 화면(실제로 확인) |
| F-API-001/005 | 기본 | `limit` 20 / 21, `offset` = 총수 | `limit=abc` | 파라미터 없음 | 비공개 페이지 제외 | 예: 기본 응답 `items` 20건 · `total_count` 30 |
| F-DATA-001/002 | 31 / 37 | — | — | — | — | 숫자 비교 두 줄 |

---

## 5. 기능 간 연계 · 정합성

| ID | 연계 | 근거 | 상태 |
|---|---|---|---|
| X-01 | 블로그 글 수 = 목록 건수 = 태그 합집합 = 검색 가능 건수 | `blog/models.py`, `search/views.py` | ✅ 목록 6건, 검색 `bread` 4건 포함 |
| X-02 | 페이지 31 = API `total_count`(30) + 루트 1 | API는 루트를 뺌 | ✅ |
| X-03 | 검색 결과 링크 = 실제 열리는 화면 | 결과 `/breads/bagel/` 등이 200 | 🔎 링크별 200 확인 필요 |
| X-04 | 메뉴 항목 = 홈의 자식 중 메뉴 표시 설정 페이지 | `navigation_tags.py` | 🔎 |
| X-05 | 문의 제출 → 제출 저장 → 메일 → 감사 화면(F-CONTACT-002/004) | `base/models.py` | 🔎 |
| X-06 | 영업 상태(F-LOC-003)는 시각에 의존, 그 외 기능은 시각 무관 | `is_open` | ✅ |
| X-07 | API 주소 필드 ↔ 설정 `BASE_URL`(F-API-002) | `settings/dev.py` | ✅ |

---

## 6. 확인되지 않은 동작 · 기존 버그로 의심되는 동작

기본 원칙: **원본 동작을 기대값으로 고정**한다. 새 판에서 달라지면 임의로 고치지 말고 `notes\decisions.md`에 판단을 적는다.

| ID | 내용 | 근거 | 다룰 방법 |
|---|---|---|---|
| B-1 | 태그 화면의 글 순서가 목록(게시일 내림차순)과 다르다. `get_posts()`에 정렬이 없어 트리 순서로 나온다(yeast: Wild Yeast → Bread and Circuses → Joy of Soda) | `blog/models.py` get_posts 정렬 없음 vs get_context `order_by('-date_published')` | 원본 순서를 기대값으로 고정. 새 판에서 달라지면 결정 기록 |
| B-2 | 영업 상태가 `datetime.now()`(시간대 무시) 기준이고, 설정은 `TIME_ZONE='UTC'` | `locations/models.py` is_open | 테스트에서 시각을 고정. 시간대 문제는 이번 범위 밖(보존) |
| B-3 | API `detail_url`이 요청 주소가 아닌 `localhost:8000` | `settings/dev.py` BASE_URL | 기대값에 포함하되, 설정 파일이 바뀌면 같이 바뀐다는 점을 기록 |
| B-4 | 매장 검색 결과가 실제로 나오는지 미확인 | 검색 `bread`에서 매장 0건 | 낱말 후보를 정해 실제 응답으로 확인 후 기대값 확정 |
| B-5 | 검색 `bread` 결과 순서(빵 → 블로그)가 어떤 기준인지 불명 | `Page.objects.filter(id__in=…)` 정렬 없음 → 트리 순서로 추정 | 순서까지 고정할지 집합만 고정할지 결정 필요 |
| B-6 | `limit` 초과 · 잘못된 값의 API 응답 미확인 | — | 4부에서 원본 응답을 먼저 기록 |
| R-1 | 외부에서 불러오는 글꼴 · 지도(Google Maps API 키가 소스에 있음) | `settings/base.py:176` | 테스트 범위 밖. 키 노출은 보안 메모로만 남김 |
| R-2 | F-MENU-003 ☰ 메뉴는 JS 동작이라 Django 테스트로 검증이 안 된다 | `bootstrap.min.js` | 최소: HTML에 속성이 있는지 확인. 실제 열림은 브라우저 수동 확인 목록으로 분리(교안 완료 조건 「화면이 원본과 같다」) |

---

## 7. 최종 검토

- **누락**: 사이트 안 화면(홈 · 블로그 · 빵 · 매장 · 검색 · 문의 · 갤러리 · 소개 · 404)과 API 3종, DB 수치를 모두 담았다. 관리 화면 · 디버그 툴바(`/__debug__/`) · 사이트맵(`/sitemap.xml`)은 범위 밖이라 뺐다. 사이트맵은 유저 기능이 아니나 올릴 때 깨질 수 있어 **후보로만 기록**한다.
- **중복 · ID**: F-코드 41개(`MENU` 6 · `BLOG` 5 · `BREAD` 4 · `LOC` 5 · `SEARCH` 7 · `CONTACT` 4 · `API` 5 · `DATA` 5 = 41개). 형식 위반 · 중복 없음. 연계 `X-` · 의심 `B-/R-`은 기능 ID가 아닌 보조 번호다.
- **데이터 구축 가능성**: 개수 의존 기능은 원본 DB 사본, 나머지는 작은 팩토리 데이터로 가능. 시각 의존(F-LOC-003/004)은 시간 고정이 전제.
- **커버리지**: 4장에 기능군별 여섯 갈래를 두었다. 🔎 · ⚠️ 항목은 4부 테스트를 만들기 전에 실제 응답으로 먼저 확정해야 한다.
- **현 단계에서 하지 않은 일**: 테스트 데이터 생성, 테스트 코드, 소스 변경 — 없음. (이 파일과 DB 조회, 서버에 GET/POST 몇 번만 했다. 문의 POST는 개발 서버에서 제출 1건이 DB에 저장되었을 수 있다 — F-CONTACT-004.)

## 8. 다음 단계 연결

- `notes\keep.md` ← 이 문서의 ✅ 항목을 「유저가 하는 일 → 보이는 결과」 한 줄씩으로 옮김
- 3부 `CLAUDE.md` ← 0.1 ID 규칙, 4장 커버리지 기준
- 4부 ← 3장 데이터 흐름, 1장 "관련 소스"로 기능–코드–테스트 매핑표 작성

---

## 9. 정정 · 확정 (2026-12-10, 기능 테스트를 만들며 확인)

위 표의 해당 줄보다 이 절이 우선한다. 근거는 원본 응답(`notes/before/`)과 원본 데이터 파일, 테스트 실행 결과.

| ID | 바뀐 내용 |
|---|---|
| F-MENU-002 | 상단 메뉴는 **6개**: Breads · Locations · Blog · Gallery · Contact Us · About (앞의 「4개」는 잘못 셈) |
| F-MENU-005 | 원본 서버는 개발 설정(`DEBUG=True`)이라 디버그 404 화면을 낸다. 테스트는 상태 코드 404만 비교 |
| F-BLOG-004 | 안내 문구 확정: `There are no blog posts tagged with "nope"` (302 → `/blog/`에서 표시) ✅ |
| F-SEARCH-005 | 확정 ✅ — `q=Iceland` → Location 6곳(Hof · Reykjavik · Vik · Selfoss · Höfn · Akranes) + 블로그 1건 |
| F-API-002 · B-3 | `127.0.0.1:8000`의 출처는 `BASE_URL`이 아니라 **DB의 Site 레코드**(hostname `127.0.0.1`, port 8000) |
| F-API-004 | 확정 ✅ — documents `total_count` 0 |
| F-API-005 · B-6 | 확정 ✅ — `limit=50` → 400 `{"message": "limit cannot be higher than 20"}` |
| F-CONTACT-004 | 확정 ✅ — 메일 받는 곳 `us@example.com`, 제목 `Contact message from Wagtail Demo site` |
| **B-7 (새로 발견)** | **화요일 · 목요일에는 매장이 영업시간이어도 항상 closed.** DB 요일 코드는 `TUES` · `THUR`(`locations/choices.py`), 코드는 `strftime('%a').upper()` = `TUE` · `THU`로 비교(`locations/models.py` is_open). 원본 동작으로 고정(T-LOC-004-REG-001 · 002) |
