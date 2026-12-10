# 지킬 기능 — 올린 뒤에도 그대로여야 하는 것

한 줄 = 「유저가 하는 일 → 보이는 결과」. 기대 결과는 2022년 원본 서버가 실제로 낸 값이다.
상세(입력 경계 · 데이터 · 소스)는 `FEATURE_CHECKLIST.md`의 같은 ID를 본다.
확인: `curl`로 응답을 확인함. 브라우저로 직접 본 줄은 `[브라우저]`에 체크한다.

## 요청의 여덟 줄 (`request.md`)

- [ ] 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 — F-MENU-001~003
- [ ] 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 — F-BLOG-001~003
- [ ] 빵: 빵마다 원산지와 종류가 보인다 — F-BREAD-002
- [ ] 매장: 영업시간과 영업 상태 문구가 보인다 — F-LOC-002~003
- [ ] 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 — F-SEARCH-001~005
- [ ] 문의: 문의를 보내면 감사 화면이 뜬다 — F-CONTACT-002
- [ ] 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다 — F-API-001~002
- [ ] 데이터: DB의 페이지와 이미지가 그대로다 — F-DATA-001~002

## 화면에서 확인한 줄 (✅만)

| 확인 | ID | 유저가 하는 일 → 보이는 결과 |
|---|---|---|
| [ ] | F-MENU-001 | `/` 를 열면 → 제목 `Welcome to the Wagtail Bakery!`이 보인다 |
| [ ] | F-MENU-002 | 위 메뉴를 누르면 → Breads · Locations · Blog · Gallery 화면이 열린다(모두 200) |
| [ ] 브라우저 | F-MENU-003 | 창을 좁혀 ☰ 를 누르면 → 메뉴가 펼쳐지고 다시 누르면 접힌다 |
| [ ] | F-MENU-004 | `/gallery/` `/about/` 를 열면 → 화면이 뜬다 |
| [ ] | F-MENU-005 | 없는 주소 `/nonexistent/` 를 열면 → 404 화면이 뜬다 |
| [ ] | F-MENU-006 | 어느 화면에서나 → 머리에 검색 상자(`q`)가 있다 |
| [ ] | F-BLOG-001 | `/blog/` 를 열면 → 6건이 게시일 내림차순으로 나온다: The Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast |
| [ ] | F-BLOG-002 | `/blog/` 를 열면 → 태그 baking · dessert · fermentation · fire · grain · sandwich · soda · yeast가 보인다 |
| [ ] | F-BLOG-003 | 블로그에서 태그 yeast를 누르면 → 그 태그의 글 3건(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda)만 남고 `Viewing all blog posts by yeast`가 보인다 |
| [ ] | F-BLOG-004 | 없는 태그 `/blog/tags/nope/` 를 열면 → `/blog/` 로 돌아간다(302) |
| [ ] | F-BREAD-001 | `/breads/` 를 열면 → 빵 11개(Anadama … Bolani)가 보인다 |
| [ ] | F-BREAD-002 | 빵 화면에서 → 원산지와 종류가 보인다. 예: Anadama = United States (New England) · Yeast bread, Anpan = Japan · Sweet bun, Baguette = France · Yeast bread |
| [ ] | F-LOC-001 | `/locations/` 를 열면 → 매장 6곳(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)이 주소와 함께 보인다 |
| [ ] | F-LOC-002 | 매장 화면에서 → 요일별 영업시간이 보인다. 예: Reykjavik = 월 09:00-18:00 … 목 09:00-22:00, 일 휴무 |
| [ ] | F-LOC-003 | 매장 화면에서 → 영업 중이면 `This location is currently open`, 아니면 `Sorry, this location is currently closed`가 보인다(지금 6곳 모두 closed. 시각에 따라 바뀜) |
| [ ] | F-SEARCH-001 | `/search/?q=bread` 를 검색하면 → Bagel · Black bread와 블로그 4건이 나온다 |
| [ ] | F-SEARCH-002 | `q=yeast` 를 검색하면 → Tracking Wild Yeast 1건만 나온다 |
| [ ] | F-SEARCH-003 | `q=zzzzqq` 를 검색하면 → `No results found`가 보인다 |
| [ ] | F-SEARCH-004 | 검색어 없이 `q=` 를 보내면 → 결과 없이 화면이 뜬다 |
| [ ] | F-CONTACT-001 | `/contact-us/` 를 열면 → subject · your_name · your_email · purpose(Comment/Question/Feedback) · body 입력칸이 보인다 |
| [ ] | F-CONTACT-002 | 모든 칸을 정상으로 채워 보내면 → `Thanks!` `We've received your message and will get back to you shortly.`가 뜬다 |
| [ ] | F-CONTACT-003 | 빈 칸이나 잘못된 이메일로 보내면 → 감사 화면이 아니라 입력 화면이 다시 뜬다 |
| [ ] | F-API-001 | `/api/v2/pages/` 를 열면 → `total_count` 30, 항목 키 `id` · `meta` · `title`, 기본 20건, 첫 항목은 id 60 홈 |
| [ ] | F-API-002 | 같은 응답에서 → `detail_url` · `html_url`이 `http://127.0.0.1:8000/…` 로 나온다 |
| [ ] | F-API-003 | `/api/v2/images/` 를 열면 → `total_count` 37 |
| [ ] | F-DATA-001 | DB의 페이지를 세면 → 31개(루트 1 + 30) |
| [ ] | F-DATA-002 | DB의 이미지를 세면 → 37개 |

## 아직 줄로 못 옮긴 것 (확인 뒤 추가)

- F-SEARCH-005 매장 검색 — 어떤 낱말로 매장이 걸리는지 미확인
- F-API-004/005 문서 API · `limit` 경계 — 원본 응답 미확인
- 블로그 태그 화면의 글 순서 — 목록 순서와 다름(⚠️ B-1). 원본 순서를 기대값으로 고정할지 결정 필요
