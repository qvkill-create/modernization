# 차이 분석 — 지금 판(2022) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

> 초안. 이 문서는 **읽기만 해서** 만들었고 코드는 고치지 않았다. 확인 방법은 줄마다 적었다.
> 근거 표기: `파일:줄` = 이 저장소 소스 · `[휠]` = PyPI의 wagtail 8.1.1 설치 파일을 직접 열어 확인 · `[메타]` = 그 패키지 메타데이터(요구 판) · `[추정]` = 직접 확인 못 함.
> 기능 ID는 `FEATURE_CHECKLIST.md` 기준.

## 0. 목표 판과 요구 범위 (메타데이터 확인)

| 패키지 | 지금(lock-2022) | 목표 쪽 최신 | 요구 범위 [메타] |
|---|---|---|---|
| Wagtail | 2.16.3 | 8.1.1 | Python ≥3.11, Django ≥5.2(분류: 5.2 · 6.0 …) |
| Django | 4.0.10 | 6.1.4(6.0.11도 있음) | Wagtail 8.1이 Django 5.2 · 6.0을 명시 지원 |
| django-modelcluster | 5.3 | 6.5.1 | Wagtail 8.1: `>=6.5,<7` |
| django-taggit | 2.1.0 | 7.0.0 | Wagtail 8.1: `>=5.0,<7` |
| django-treebeard | 4.7.1 | 7.0.3 | Wagtail 8.1: `>=4.8,<6` ⚠️ 최신 7.0.3은 범위 밖 — pip가 5.x로 고를 것 |
| djangorestframework | 3.15.1 | — | Wagtail 8.1: `>=3.18.0` |
| django-filter | 21.1 | — | Wagtail 8.1: `>=23.3` |
| draftjs_exporter | 2.1.7 | — | Wagtail 8.1: `>=7.3.0,<8` |
| Willow | 1.4.1 | — | Wagtail 8.1: `Willow[heif]>=1.11.0` |
| beautifulsoup4 | 4.9.3 | — | Wagtail 8.1: `>=4.13.3,<5` |
| Pillow | 9.5.0 | — | Wagtail 8.1: `>=9.1.0` (Python 3.12는 Pillow 10 이상 필요 [추정]) |
| 새로 필요 | — | — | django-permissionedforms · django-ninja · pydantic · laces · django-tasks · modelsearch · swapper |
| django-debug-toolbar | 3.8.1 | 9.0.0 | 9.x는 Django `>=5.2` — 3.x는 Django 4 계열 |
| wagtailfontawesome | 1.1.4 | 1.2.1 | 요구 범위는 넓음(`wagtail>=1.4`) |
| django-dotenv | 1.4.1 | 1.4.1 | 의존 없음 |

## 1. 올리기를 막는 것 (설치·실행 자체가 안 됨)

| # | 막는 것 | 근거 | 영향 기능 | 풀이 방향 (참고) |
|---|---|---|---|---|
| G-01 | **`wagtail.core` 패키지가 없다.** 8.1에는 `wagtail/core/`가 없고 `wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail.urls`로 옮겨졌다 | [휠] `wagtail/core/` 없음, `wagtail/models/` 있음 · 쓰는 곳: `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8`, `urls.py:9` | **전 기능**(앱이 안 뜸) | import 경로 바꾸기(codemod `wagtail updatemodulepaths`) |
| G-02 | **INSTALLED_APPS의 `wagtail.core`**(앱 이름)가 없다 | `settings/base.py:60` · [휠] 앱 패키지 없음 | 전 기능 | 항목 삭제 또는 새 앱 이름. 앱 레이블(`wagtailcore`)은 그대로라 DB 테이블 이름은 유지될 것 [추정] |
| G-03 | **`wagtail.admin.edit_handlers`가 없다** — `wagtail.admin.panels`로 이동 | `base/models.py:8-15`, `blog/models.py:13`, `breads/models.py:7-9`, `locations/models.py:10` · [휠] `wagtail/admin/edit_handlers` 없음, `wagtail/admin/panels/` 있음 | 전 기능(모델 정의 단계 실패) | import 경로 변경 |
| G-04 | **`StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` 클래스가 없다** — `FieldPanel`로 합쳐짐 | 사용: `base/models.py:14,19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:18,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170` · [휠] 세 클래스 모두 없음 | 전 기능(모델 정의 단계 실패) | `FieldPanel('이름')`으로 바꾸기. 관리 화면 동작이라 유저 화면과는 무관 |
| G-05 | **`wagtail.snippets.edit_handlers`가 없다** | `blog/models.py:18` · [휠] 없음 | 블로그 | import 삭제 또는 `FieldPanel` |
| G-06 | **`wagtail.contrib.modeladmin`이 없다** — 별도 패키지 `wagtail-modeladmin`(2.5.0)으로 분리 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,24-72` · [휠] `wagtail/contrib/modeladmin/` 없음 · [메타] wagtail-modeladmin 2.5.0 `Wagtail>=7.0`, Django 5.2·6.0 지원 | 관리 화면 메뉴(범위 밖), 하지만 앱 기동에 영향 | 패키지 추가 + INSTALLED_APPS/import 수정, 또는 해당 관리 메뉴 제거(결정 필요) |
| G-07 | **마이그레이션 파일이 옛 경로를 직접 import한다** — `wagtail.core.fields` · `wagtail.core.blocks` | `base/migrations/0001_initial.py`(9줄), `0002_auto_20170329_0055.py`(6), `blog/migrations/0001`(4)·`0003`(3), `breads/migrations/0001`(4)·`0003`(3), `locations/migrations/0001`(4)·`0003`(3) — 합계 **36줄** | 전 기능(`migrate`·`makemigrations` 단계) | 마이그레이션 안의 import 경로 수정. 이미 적용된 마이그레이션의 의미는 바꾸지 않아야 한다 |
| G-08 | **`wagtail.search.models.Query`가 없다** — `wagtail.contrib.search_promotions.models`에 있다 | `search/views.py:6,38` · [휠] `wagtail/search/models.py`에 `class Query` 없음, `search_promotions/models.py`에 있음 | 검색(F-SEARCH-001~004,007) | import 경로 변경. `Query.get`/`add_hit` 존재 여부는 별도 확인 필요 ⚠️ |
| G-09 | **`wagtail.contrib.search_promotions`가 INSTALLED_APPS에 있어야 Query 사용 가능**(이미 있음) | `settings/base.py:43` | 검색 | 유지 |
| G-10 | **`urls.py`가 `wagtail.core.urls`를 쓴다** — `wagtail.urls`로 이동 | `urls.py:9,52` · [휠] `wagtail/urls.py` 있음 | 전 화면(주소 연결) | 경로 변경 |
| G-11 | **Python 3.10 환경이라 설치 자체가 안 됨** | [메타] Wagtail 8.1 `Requires-Python >=3.11` · 현재 `.venv` Python 3.10.22 | 전 기능 | 새 가상환경(`.venv312`) |
| G-12 | **Django 4.0은 Wagtail 5.0 이상이 지원하지 않는다** | [메타] 8.1은 Django ≥5.2 · 현재 `requirements/base.txt:1` `Django>=4.0,<4.1` | 전 기능 | 요구 파일 갱신 |
| G-13 | **`requirements/base.txt`의 상한 고정이 목표 판과 모순** | `requirements/base.txt:1,3,4,5`: `Django<4.1`, `wagtail<2.17`, `wagtailfontawesome<1.2`, `django-debug-toolbar<4` | 설치 | 파일을 새 범위로 고침 |
| G-14 | **debug-toolbar 3.x는 Django 5.2+를 지원하지 않는다** | `settings/base.py:66,78`, `urls.py:5,24`, `requirements/base.txt:5` · [메타] 9.0.0은 `django>=5.2` | **모든 화면**(미들웨어와 `/__debug__/` URL을 항상 건다) | 9.x로 올리거나, 개발용 도구를 분리 |

## 2. 올리면 깨질 수 있는 것 (기동은 되어도 동작이 달라질 수 있음)

| # | 위험 | 근거 | 영향 기능 | 위험도 · 확인 방법 |
|---|---|---|---|---|
| G-20 | **`USE_L10N` 설정이 Django 5에서 제거됨**(무시되거나 경고) | `settings/base.py:152` | 날짜·숫자 표시(블로그 게시일 `{{ blog.date_published }}`) 형식이 달라질 수 있음 | 중. 전후 화면의 게시일 문자열 비교 — F-BLOG-005 |
| G-21 | **StreamField 저장 방식 변화** — 2.16 DB는 `text` 컬럼(`blog_blogpage.body text NOT NULL`)에 옛 형식, 8.1 `StreamField`는 JSON 방식이 기본 | `bakerydemodb`의 `blog_blogpage` 스키마(`body text NOT NULL`, 직접 조회) · [휠] `wagtail/fields.py`에 `use_json_field` 인자 있음 · 모델 `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | **본문이 있는 모든 화면**(블로그 · 빵 · 매장 · 홈 · 갤러리 · 문의 화면) | **높음**. DB를 올린 뒤 본문 렌더링이 그대로인지 화면 · 테스트로 확인 — F-BLOG-005 외 본문 표시 |
| G-22 | **`StreamField(...)` 인자 형식 변화 가능성** | `base/models.py:124-125` 등 · [추정] 인자 형식 변화 여부 미확인 | 본문 모델 전체 | 중. 모델 로드 · `makemigrations --check` — F-DATA-005 |
| G-23 | **새 마이그레이션이 생겨 DB가 변경됨**(wagtail 앱들의 2.16 이후 마이그레이션 다수) | [추정] 올릴 때 `migrate`가 수십 개 실행 | 데이터(F-DATA-001~004) | 높음. DB를 올리기 전에 복사해 두고(`bakerydemodb.before`), 올린 뒤 페이지 31 · 이미지 37 · 경로 비교 |
| G-24 | **검색 엔진이 `modelsearch`로 바뀜** — 검색 색인 구조 변경, 데이터베이스 백엔드 경로 유지 여부 확인 필요 | `settings/base.py:179-184`(`wagtail.search.backends.database`), `search/views.py:20-27` · [휠] `wagtail/search/backends/database/`는 있음, `wagtail/search/models.py`는 `modelsearch.abstract_models`를 import | 검색(F-SEARCH-001~003,005) | **높음**. 올린 뒤 색인을 다시 만들어야 할 수 있음(`update_index`). 검색 결과와 순서 비교 |
| G-25 | **검색 쿼리 API 변화**: `BlogPage.objects.live().search(q)` 결과를 `p.page_ptr.id`로 풀어 쓴다 | `search/views.py:20-27` | 검색 결과 구성과 순서(F-SEARCH-001, B-5) | 중. `page_ptr`는 `Page` 하위 모델이라 유지될 가능성이 높음 [추정] |
| G-26 | **`RoutablePageMixin` 경로(`@route`) · `Tag` 연결 · `ClusterTaggableManager`** | `blog/models.py:7-12,60+` · [메타] modelcluster 6.5, taggit 7(Wagtail은 `<7` 요구) | 블로그 태그 화면(F-BLOG-003,004) | 중. 태그 주소 · 태그 글 순서(B-1) 전후 비교 |
| G-27 | **`wagtailfontawesome`이 `pkg_resources`를 쓴다**(setuptools 81에서만 동작하도록 lock에 박혀 있음) | `lock-2022.txt` 2번째 줄 주석, `.venv/.../wagtailfontawesome/wagtail_hooks.py:2` | 관리 화면 아이콘(범위 밖), 하지만 앱 기동 시 import | 중. 1.2.1이 이를 고쳤는지 확인 필요 ⚠️ |
| G-28 | **`wsgi.py` · `manage.py`의 `dotenv.read_dotenv`** — `django-dotenv`는 그대로 쓸 수 있으나 `.env`가 없어 경고만 나온다 | `bakerydemo/wsgi.py:12,16`, `manage.py:5,9` | 서버 기동 | 낮음 |
| G-29 | **`WAGTAIL_I18N_ENABLED` · `wagtail.locales` · `wagtail.contrib.simple_translation`** | `settings/base.py:56,59,189` · [휠] 앱들은 모두 있음 | API `locale` 필드(F-API-001), 메뉴/언어 | 낮음~중. API 응답 키 비교 |
| G-30 | **API 응답 형식**: `/api/v2/pages/`의 항목 이름 · 값이 달라질 수 있음(새 필드, `meta` 키 추가, `detail_url` 규칙) | `api.py:1-20`, `urls.py:22-23`, `settings/dev.py:8`(`BASE_URL`) | 외부 연동 API(F-API-001~005) | **높음**. 올리기 전 응답 전체를 파일로 저장해 둔다(`notes\api-before.json` 등) 후 키 · 값 비교 |
| G-31 | **`FormPage`/`AbstractEmailForm` 필드 · 저장 방식** — 제출 저장, 이메일 전송 설정 | `base/models.py:18,330-360`, `base/migrations/0005_formfield_clean_name.py` · [휠] `AbstractEmailForm` 있음 | 문의(F-CONTACT-001~004) | 중. 정상 제출 · 오류 제출 · 입력칸 이름 비교 |
| G-32 | **정렬 · 쿼리 결과 순서**가 DB/새 판에서 달라질 수 있는 곳 — `get_posts()`(정렬 없음), 검색 `id__in`(정렬 없음), `Paginator`가 정렬 없는 쿼리를 받음 | `blog/models.py:BlogIndexPage.get_posts`, `search/views.py:28-30`, `search/views.py:45` | 태그 화면 순서(B-1), 검색 순서(B-5), 쪽 나눔 | 중. 새 판에서 순서가 바뀌면 판단 필요 |
| G-33 | **모바일 ☰ 메뉴**: jQuery 1.12.4 + bootstrap.js 3.3.7 + `data-toggle="collapse"` | `templates/base.html:42-43`, `templates/includes/header.html:65,80`, `static/js/` 4개 | 메뉴(F-MENU-003) | 중. **JS는 Python 판과 무관해서 이번 올리기에서는 안 바뀐다.** 현대화(JS 교체) 범위로 갈지 결정 필요. 지금은 유지 |
| G-34 | **FontAwesome 글꼴**: 마이그레이션 · 템플릿이 `fa-*` 클래스에 의존 | `templates/includes/footer.html:9-18`, `base/blocks.py` 아이콘 인자(`icon='fa-paragraph'`) | 화면 표시(푸터 아이콘) | 낮음. 위 G-33과 같이 결정 |
| G-35 | **템플릿 태그 라이브러리 이름**: `{% load wagtailcore_tags wagtailimages_tags wagtailuserbar wagtailfontawesome %}` | `templates/**` | 모든 화면 | 낮음. 태그 이름은 유지될 가능성이 높음 [추정]. 서버 기동 후 화면 200으로 확인 |
| G-36 | **`/sitemap.xml`**(`wagtail.contrib.sitemaps.views.sitemap`) | `urls.py:8,22` · [휠] `sitemaps/views.py`에 `sitemap` 있음 | 화면 아님(체크리스트 후보) | 낮음 |
| G-37 | **운영용 의존성**(`elasticsearch==5.5.3`, `boto3==1.9.189`, `django-storages<1.9`, `whitenoise<5.1`, `psycopg2<3`, `google-cloud-storage==1.20.0`)이 오래된 상한을 건다 | `requirements/production.txt:2,4,6-12`, `settings/production.py:54,91,101,110` | 운영 배포(이번 범위 밖) | 결정 필요: 이번 올리기에서 **`requirements/base.txt`만** 다룬다고 정하고, production은 기록만 남길지 |
| G-38 | **시간 의존**: `LocationPage.is_open()`이 `datetime.now()` 사용, `USE_TZ=True` · `TIME_ZONE='UTC'` | `locations/models.py:is_open`, `settings/base.py:148,154` | 매장 영업 상태(F-LOC-003/004) | 낮음~중. Django 6에서 시간대 처리가 달라지는지 확인, 테스트는 시각 고정 |

## 3. 올리기를 막지 않는 것(그대로 둬도 됨)

| 항목 | 근거 |
|---|---|
| Pillow 9.5.0 자체는 Wagtail 8.1이 막지 않는다(`>=9.1.0`). **Python 3.12용 설치 파일이 없는 것**이 문제이고, 이는 새 가상환경에서 Pillow를 올리면 풀린다 | [메타] Wagtail 8.1 Pillow `>=9.1.0` |
| `django-dotenv` 1.4.1은 올릴 필요 없음 | [메타] 의존 없음 |
| `RoutablePageMixin` · `FieldPanel` · `InlinePanel` · `MultiFieldPanel` · `AbstractEmailForm` · `sitemap`은 8.1에도 있다 | [휠] 확인 |

## 4. 근거 점검 (이 초안이 맞는지)

- 근거가 빈 줄: 없음. 단, `[추정]`이 붙은 G-23 · G-25 · G-27 · G-35, `⚠️`이 붙은 G-08 · G-27은 **새 가상환경에 8.1을 실제로 깔고 `manage.py check`를 돌려 확인**해야 확정된다.
- 체크리스트의 기능 ID가 빠짐없이 걸려 있는지: MENU(G-33,35) · BLOG(G-20,21,26,32) · BREAD(G-21) · LOC(G-21,38) · SEARCH(G-08,24,25,32) · CONTACT(G-31) · API(G-30,29) · DATA(G-23,21) — 모두 한 번 이상.
- 실제로 설치해 보기 전에 정할 것: G-06(모델어드민 메뉴를 살릴지), G-33(JS 교체를 이번 범위에 넣을지), G-37(production 요구 파일 포함 여부), B-1(태그 순서 고정).

## 5. 정정 (2026-12-10)

- G-30 · F-API-002: API 주소 필드의 `127.0.0.1:8000`은 `settings/dev.py`의 `BASE_URL`이 아니라 **DB Site 레코드**에서 온다. 올린 뒤 Site 레코드가 그대로면 값도 그대로여야 한다.
- 원본 데이터 파일(`base/fixtures/bakerydemo.json`)에 `wagtailsearch.query` · `querydailyhits`가 들어 있다. Wagtail 8.1에서는 `Query`가 `search_promotions`로 옮겨져 **이 파일을 그대로 `loaddata`하면 실패할 수 있다**(G-08과 같은 뿌리). 테스트는 이 모델을 건너뛰는 로더로 우회했다(`tests/base.py`). `load_initial_data` 명령 자체를 쓸지는 올리기 단계에서 판단.
