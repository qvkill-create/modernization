# 풀 문제 — gap.md에서 고른 것 (초안)

각 문제는 **문제 · 근거 · 완료 상태 · 확인 방법** 네 가지다. 근거의 G-번호는 `gap.md`, F-번호는 `FEATURE_CHECKLIST.md`.
명령은 `modernize\bakerydemo`에서, 새 가상환경 `.venv312` 기준. (`$py = .\.venv312\Scripts\python.exe`)

## 이번 범위 결정 (decisions.md에도 기록)

| 결정 | 선택 | 까닭 |
|---|---|---|
| 관리 화면 메뉴(modeladmin) | `wagtail-modeladmin` 패키지로 **그대로 옮김**(내장 snippets 이관은 하지 않음) | 관리 화면은 범위 밖. 가장 작은 변경으로 앱만 뜨게 한다 |
| ☰ 메뉴 JS(jQuery · bootstrap) | **이번에는 유지** | Python 판과 무관. 교체는 별도 현대화로 남긴다 |
| 요구 파일 | `requirements/base.txt`만 올림. `production.txt`는 **기록만** | 운영 배포는 범위 밖 |
| 태그 화면 글 순서(B-1) | **원본 순서 그대로 고정** | 새 판에서 달라지면 그때 판단 |

---

## 푸는 문제

### P-1. 목표 판을 설치할 수 있는 환경과 요구 파일

- **문제**: Python 3.10 · 상한이 고정된 요구 파일(`Django<4.1`, `wagtail<2.17`, `debug-toolbar<4`, `wagtailfontawesome<1.2`) 때문에 Wagtail 8.1을 설치할 수 없다.
- **근거**: G-11, G-12, G-13, G-14 — `requirements/base.txt:1,3,4,5`, Wagtail 8.1 메타데이터 `Python>=3.11`, `Django>=5.2`
- **완료 상태**: `.venv312`(Python 3.12)에 Wagtail 8.1.x · Django 6.x가 깔리고, `pip check`가 충돌 없음. `requirements/base.txt`가 새 범위로 바뀜. 원본 `.venv`는 그대로
- **확인 방법**: `& $py --version` → 3.12.x · `& $py -m pip show wagtail django` → 8.1.x, 6.x · `& $py -m pip check` → `No broken requirements found`

### P-2. `wagtail.core` 옛 경로 → 새 경로 (코드 · 설정 · URL)

- **문제**: `wagtail.core`가 8.1에 없어 앱이 시작되지 않는다.
- **근거**: G-01, G-02, G-10 — `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8`, `urls.py:9,52`, `settings/base.py:60`
- **완료 상태**: 소스 · 설정에 `wagtail.core`가 남아 있지 않고 `manage.py check`가 오류 없음
- **확인 방법**: `Select-String -Path bakerydemo -Pattern "wagtail\.core" -Recurse`(마이그레이션 제외) → 0건 · `& $py manage.py check` → `no issues`

### P-3. 패널 클래스와 `edit_handlers` 이관

- **문제**: `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`과 `wagtail.admin.edit_handlers` · `wagtail.snippets.edit_handlers`가 8.1에 없다. 모델 정의 단계에서 실패한다.
- **근거**: G-03, G-04, G-05 — `base/models.py:8-15,19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:13,18,82-83,156`, `breads/models.py:7-9,127-128,174`, `locations/models.py:10,123,169-170`
- **완료 상태**: 모든 패널이 `FieldPanel`(`wagtail.admin.panels`)로 바뀌고 모델이 로드됨. 화면 기능은 변화 없음
- **확인 방법**: 위 세 이름 · 두 모듈 경로 검색 → 0건 · `manage.py check` 통과 · `makemigrations --check --dry-run`에서 의도하지 않은 변경 없음

### P-4. modeladmin 분리 패키지 적용

- **문제**: `wagtail.contrib.modeladmin`이 8.1에 없어 설정과 `wagtail_hooks.py`가 실패한다.
- **근거**: G-06 — `settings/base.py:57`, `base/wagtail_hooks.py:1-2,24-72`; `wagtail-modeladmin` 2.5.0은 `Wagtail>=7.0`, Django 5.2·6.0 지원
- **완료 상태**: `wagtail_modeladmin`으로 import와 INSTALLED_APPS가 바뀌고 기동됨. 관리 화면 동작 자체는 검증 범위 밖
- **확인 방법**: `Select-String ... "contrib.modeladmin"` → 0건 · `manage.py check` 통과 · 서버가 켜짐

### P-5. 마이그레이션 파일의 옛 import

- **문제**: 마이그레이션 8개 파일이 `wagtail.core.fields` · `wagtail.core.blocks`를 직접 import해 `migrate` 단계에서 실패한다.
- **근거**: G-07 — `base/migrations/0001_initial.py`(9줄)·`0002`(6), `blog/migrations/0001`(4)·`0003`(3), `breads/migrations/0001`(4)·`0003`(3), `locations/migrations/0001`(4)·`0003`(3) — 합계 36줄
- **완료 상태**: import 경로만 바뀌고 마이그레이션의 의미(필드 · 순서 · 의존)는 변하지 않음. 새 DB와 복사한 기존 DB 양쪽에서 `migrate`가 끝남
- **확인 방법**: `manage.py migrate` 성공(새 DB) · `makemigrations --check --dry-run` → `No changes detected` · `git diff`에서 마이그레이션 변경이 import 줄뿐

### P-6. 기능을 깨는 개별 API: 검색 `Query`와 검색 엔진

- **문제**: `Query`의 위치가 바뀌었고, 8.1의 검색은 `modelsearch` 기반이라 결과 · 순서가 달라질 수 있다.
- **근거**: G-08, G-09, G-24, G-25, G-32 — `search/views.py:6,20-30,38,45`, `settings/base.py:179-184`
- **완료 상태**: `/search/?q=bread` · `q=yeast` · `q=zzzzqq` · `q=`가 원본과 같은 결과(F-SEARCH-001~004). 색인이 필요하면 만들고 기록
- **확인 방법**: 올리기 전에 저장한 원본 응답(`notes\before\search-*.html`)과 새 서버 응답의 결과 항목 · 순서 비교 · 검색 테스트 통과

### P-7. 본문(StreamField) 저장 방식

- **문제**: DB의 `body`는 `text` 컬럼에 옛 형식으로 저장되어 있고, 8.1은 JSON 방식이 기본이라 본문이 안 보일 수 있다.
- **근거**: G-21, G-22 — `bakerydemodb`의 `blog_blogpage.body text NOT NULL`, `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`
- **완료 상태**: 본문이 있는 화면(블로그 글 · 빵 · 매장 · 홈 · 갤러리 · 문의)의 본문이 원본과 같다. 필요한 데이터 이관은 DB 복사본으로 먼저 시험
- **확인 방법**: 원본 서버에서 저장한 화면의 본문 텍스트와 새 서버 화면 비교 · F-BLOG-005 및 본문 포함 화면 200 · 본문이 비어 보이는 페이지 0건

### P-8. DB를 올려도 데이터가 그대로

- **문제**: 올리면 wagtail 앱들의 새 마이그레이션이 많이 실행되어 데이터가 바뀔 수 있다. 되돌릴 기준이 필요하다.
- **근거**: G-23 — F-DATA-001~004: 페이지 31 · 이미지 37 · 경로 · 제목 · 공개 상태
- **완료 상태**: 올린 DB에서 페이지 31 · 이미지 37, `url_path` · 제목 · `live`가 원본과 같다. 올리기 전 `..\bakerydemodb.before`가 있다
- **확인 방법**: 올리기 전후 같은 조회(Page · Image 수, 경로 목록)를 돌려 비교 · `Test-Path ..\bakerydemodb.before`

### P-9. 외부 연동 API 응답 보존

- **문제**: `/api/v2/pages/` 응답의 키 · 값이 판이 바뀌며 달라질 수 있다(`meta` 키 추가, `locale`, `detail_url` 규칙).
- **근거**: G-30, G-29 — `api.py:1-20`, `urls.py:22-23`, `settings/dev.py:8` · F-API-001~003: `total_count` 30 · 이미지 37 · `detail_url`이 `localhost:8000`
- **완료 상태**: 응답의 항목 이름과 값이 원본과 같다. 달라진 키는 하나씩 판단해 `decisions.md`에 기록
- **확인 방법**: 올리기 전에 `notes\before\api-pages.json` · `api-images.json` 저장 → 올린 뒤 같은 요청의 응답을 키 · 값 단위로 비교

### P-10. 설정 · 도구(Django 6 호환)

- **문제**: 개발 도구와 설정이 새 Django와 맞지 않는다. `debug_toolbar` 3.x는 Django 5.2+를 지원하지 않고(모든 화면이 걸림), `USE_L10N`은 제거되었고, `wagtailfontawesome`은 `pkg_resources`를 쓴다.
- **근거**: G-14, G-20, G-27, G-28 — `settings/base.py:66,78,152`, `urls.py:5,24`, `.venv/.../wagtailfontawesome/wagtail_hooks.py:2`
- **완료 상태**: 서버가 경고 없이(또는 기록한 경고만) 켜지고, 게시일 등 날짜 표시가 원본과 같다
- **확인 방법**: `& $py -Wa manage.py check` 결과 확인 · 블로그 게시일 문자열 전후 비교(F-BLOG-001, F-BLOG-005) · `/`가 200

### P-11. 문의 폼과 태그 · 순서 보존

- **문제**: 폼 · 태그 · 정렬 없는 쿼리는 새 판에서 동작이 달라질 수 있다.
- **근거**: G-26, G-31, G-32 — `blog/models.py`(`tag_archive`, `get_posts`), `base/models.py:18,330-360`, 원본 순서 B-1
- **완료 상태**: 태그 화면(F-BLOG-003, 004)의 글과 **순서**, 문의 정상 · 오류 제출(F-CONTACT-001~003)이 원본과 같다
- **확인 방법**: 기능 테스트 통과 · `/blog/tags/yeast/` 순서가 Tracking Wild Yeast → Bread and Circuses → The Joy of (Baking) Soda

### P-12. 지키는 JS · 시간 의존 동작 (손대지 않고 확인만)

- **문제**: ☰ 메뉴는 JS가 그대로라 안 바뀌는 것이 정상이지만, 템플릿 · 정적 파일 처리가 바뀌면 깨질 수 있다. 영업 상태는 시각에 의존한다.
- **근거**: G-33, G-34, G-35, G-38 — `templates/base.html:42-43`, `templates/includes/header.html:65,80`, `locations/models.py:is_open`
- **완료 상태**: 모든 화면이 200이고 `data-toggle="collapse"` 속성과 두 JS 파일이 로드된다. ☰가 브라우저에서 열리고 닫힌다. 영업 상태 문구가 시각 고정 테스트에서 기대값과 같다
- **확인 방법**: 화면 응답 200 · 정적 JS 요청 200 · **브라우저에서 좁은 창으로 직접 확인**(자동으로 못 봄) · 시각 고정 테스트

---

## 풀지 않는 것 (이유 포함)

| 항목 | 이유 |
|---|---|
| G-33 JS 교체(jQuery · bootstrap 최신화), G-34 FontAwesome 교체 | 이번 범위 밖. P-12에서 현상 유지만 확인 |
| G-36 `/sitemap.xml` | 유저 기능 아님. 시간이 되면 200만 확인 |
| G-37 production 요구 파일 | 범위 밖. `decisions.md`에 기록만 |
| G-29 언어 · 지역 설정 | P-9에서 API `locale` 키만 비교 |
| 관리 화면(`/admin/`) 동작 | 교안 범위 밖 |

## 순서 힌트 (로드맵에서 확정)

P-1 → P-2 · P-3 · P-4 · P-5(앱이 뜨게 하는 묶음) → P-10 → P-8 · P-7 → P-6 · P-9 · P-11 → P-12. 앞 단계가 끝나야 뒤 단계의 화면 비교가 가능하다.

## 올리기 전에 먼저 해 둘 것 (기준점)

1. 서버를 끈다. 2. `Copy-Item bakerydemodb ..\bakerydemodb.before` 3. 원본 서버에서 화면 · API 응답을 `notes\before\`에 저장(P-6 · P-7 · P-9의 비교 기준) 4. 테스트를 커밋하고 태그를 단다.

## 확인 상태

- 문제마다 근거와 확인 방법이 있다. 단, G-21 · G-24 · G-27 등 `[추정]` 항목에 기댄 P-6 · P-7 · P-10은 **새 가상환경에 설치해 보기 전에는 확정되지 않는다**.
