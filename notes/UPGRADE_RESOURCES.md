# 이관용 참고 문서 · MCP 목록 — 단계별

> 작성: 2026-12-10. `notes\gap.md`의 문제와 완료 조건(Wagtail 8.1 · Django 6 · Python 3.12, 유저 기능 그대로)을 기준으로 골랐다.
> 표기: ✅ = 웹 검색 결과에 실제로 나온 주소 · ⚠️ = 검색에 안 나왔거나 내용을 직접 확인하지 못함(쓰기 전에 열어 볼 것)
> 이 문서는 `ROADMAP.md`가 아직 없어서, 아래 **임시 단계 이름**(S0~S5)을 쓴다. 로드맵이 생기면 이름만 맞춘다.

## 단계 이름 (임시)

| 단계 | 하는 일 | gap.md 항목 |
|---|---|---|
| S0 | 기준점: 기능 테스트 고정 · DB 복사 · API 응답 저장 | G-23, G-30 |
| S1 | 새 가상환경(Python 3.12)과 의존성 판 정하기 | G-11~14, G-37 |
| S2 | 코드 경로 이관: `wagtail.core` · 패널 · modeladmin · `Query` · URL | G-01~10 |
| S3 | DB 이관: 마이그레이션 · StreamField · 설정(`USE_L10N` 등) | G-07, G-20~23 |
| S4 | 검색 · API · 폼 동작 확인과 수정 | G-24~26, G-29~32 |
| S5 | 최종 검증: 보안 · 경고 · 전후 비교 | 완료 조건 4가지 |

## 1. Wagtail 공식 문서

| 문서 | 주소 | 쓰이는 단계 · 한 줄 설명 |
|---|---|---|
| Upgrading Wagtail (지원 판 표 + 올리는 순서) | ✅ https://docs.wagtail.org/en/stable/releases/upgrading.html (기계가 읽기 쉬운 `.md`판: https://docs.wagtail.org/en/stable/releases/upgrading.html.md) | **S1** — Wagtail 판마다 쓸 수 있는 Django · Python 조합 표. 이 문서는 Python · Django 올리기와 Wagtail 올리기를 따로 하라고 권한다(검색 결과 요약) |
| Wagtail 8.0 release notes (Upgrade considerations) | ✅ https://docs.wagtail.org/en/latest/releases/8.0.html (`.md`: https://docs.wagtail.org/en/latest/releases/8.0.html.md) | **S2·S4** — 6.4~7.3에서 제거된 기능 목록과 8.0 변경점. 검색 때는 「IN DEVELOPMENT」 표시본이 섞여 있어 현재 판 내용을 다시 확인할 것. 8.1 노트는 같은 폴더의 `8.1.html`로 추정 ⚠️ |
| Wagtail 6.0 release notes | ✅ https://docs.wagtail.org/en/v6.0/releases/6.0.html | **S2** — 「removal of deprecated features from 4.2~5.1」 절이 있는 판. `wagtail.core`와 `edit_handlers` 같은 옛 경로 제거와 관련 [정확한 항목은 직접 확인 ⚠️] |
| Wagtail 3.0 release notes | ✅ https://docs.wagtail.org/en/v6.0/releases/3.0.html | **S2** — `wagtail.core.models` → `wagtail.models` 등 「Changes to module paths」와, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`을 `FieldPanel`로 대체한 내용 |
| 「wagtail.core and wagtail.admin.edit_handlers deprecation」 토론 | ✅ https://www.github.com/wagtail/wagtail/discussions/11664 | **S2** — 옛 경로가 왜, 언제 없어졌는지 설명하는 이슈 토론 |
| Management commands (`updatemodulepaths`) | ✅ https://docs.wagtail.org/en/7.2/reference/management_commands.html | **S2** — import 경로를 기계적으로 바꾸는 `wagtail updatemodulepaths` 사용법(`--list` · `--diff`). 이 명령이 `wagtail.core`→`wagtail.models`까지 덮는지는 직접 확인 ⚠️ |
| Wagtail 5.0 release notes | ✅ https://docs.wagtail.org/en/v5.2/releases/5.0.html | **S2** — ModelAdmin 제거 예고 · StreamField 관련 변경이 시작된 판(올릴 때 거쳐 가는 판) |
| StreamField migrations | ✅ https://docs.wagtail.org/en/6.4/advanced_topics/streamfield_migrations.html | **S3** — StreamField 데이터를 옮기는 도구(`MigrateStreamData`)와 JSON 저장 방식 설명. 필요하면 쓰는 도구이고, 이 사이트에서 필요한지는 S3에서 판단 |
| StreamField data migration reference | ✅ https://docs.wagtail.org/en/v5.2/reference/streamfield/data_migrations.html | **S3** — 위 도구의 클래스 · 연산 참조 |
| Migrating from ModelAdmin to Snippets | ✅ https://docs.wagtail.org/en/v5.2/reference/contrib/modeladmin/migrating_to_snippets.html | **S2** — modeladmin을 snippets · `ModelViewSet`으로 바꾸는 방법(관리 메뉴를 살릴 때 · gap G-06) |
| wagtail-modeladmin 이관 안내 | ✅ https://wagtail-modeladmin.readthedocs.io/en/stable/migrating.html | **S2** — 분리된 패키지로 그대로 옮기는 법(`wagtail.contrib.modeladmin` → `wagtail_modeladmin`). 패키지가 유지보수 모드이고 내장 기능으로 옮기길 권한다는 안내가 있다 |
| wagtail-modeladmin (PyPI) | ✅ https://pypi.org/project/wagtail-modeladmin/ | **S1·S2** — 요구 판(`Wagtail>=7.0`), 지원 Django 판 확인 |
| Wagtail 문서의 AI용 색인 | ✅ https://docs.wagtail.org/en/latest/llms.txt · 전체본 `llms-full.txt` (7.4판 주소가 검색에 나옴: https://docs.wagtail.org/en/v7.4/llms-full.txt) | **S2~S4** — Claude에게 문서를 통째로 읽히고 싶을 때 쓰는 단일 텍스트. 8.1판 전체본 주소는 확인 ⚠️ |
| modelsearch (Wagtail 8.1의 검색 색인 엔진) | ⚠️ 문서 주소를 검색에서 못 찾음. PyPI 패키지명 `modelsearch` (설치 파일 메타데이터에서 확인: Wagtail 8.1 요구 `>=1.3.2,<1.4`) | **S4** — 검색 결과가 달라질 때 원인을 찾는 문서. 주소는 PyPI 프로젝트 페이지에서 따라간다 |

## 2. Django · Python · 주변 패키지

| 문서 | 주소 | 쓰이는 단계 · 한 줄 설명 |
|---|---|---|
| Django 6.0 release notes | ✅ https://docs.djangoproject.com/en/6.0/releases/6.0/ (6.1 목록: https://docs.djangoproject.com/en/6.1/releases/6.0/) | **S1·S3** — Django 6.0이 지원하는 Python 3.12~3.14, 5.2까지가 3.10·3.11 마지막이라는 점, 비호환 변경점 |
| Django 6.1 release notes | ✅ https://docs.djangoproject.com/en/6.1/releases/6.1/ | **S1** — 6.0이 아닌 6.1을 고를 때 확인(검색 결과 기준으로는 「개발 중」 표시가 남아 있던 판 ⚠️). Wagtail 8.1이 지원하는 Django 판은 메타데이터상 5.2·6.0 이상 |
| Django Deprecation Timeline | ✅ https://docs.djangoproject.com/en/dev/internals/deprecation | **S3** — 어떤 설정 · API가 어느 판에서 제거됐는지(예: `USE_L10N`, gap G-20) |
| Python 3.12 What's New | ✅ https://docs.python.org/3.12/whatsnew/3.12.html | **S1** — `distutils` · `imp` · `asyncore` 제거 등. 옛 패키지가 Python 3.12에서 깨지는 원인 확인(gap G-27의 `pkg_resources`는 setuptools 몫이라 이 문서로는 직접 확인 안 됨 ⚠️) |
| django-upgrade (Adam Johnson) | ✅ https://pypi.org/project/django-upgrade/ · 소개 https://adamj.eu/tech/2021/09/16/introducing-django-upgrade/ | **S2·S3** — Django 판 목표를 주면 옛 API를 기계적으로 바꿔 주는 도구. 일부는 모델을 바꿔 마이그레이션이 필요하니 `makemigrations --check`를 같이 돌린다 |
| django-codemod | ✅ https://github.com/browniebroke/django-codemod | **S2·S3** — 위와 같은 용도의 다른 도구(느리지만 변환 범위가 다를 수 있음) |
| django-debug-toolbar 변경 내역 | ⚠️ https://django-debug-toolbar.readthedocs.io/en/latest/changes.html (검색에 안 나옴, 알려진 주소) | **S1·S2** — 9.x가 Django 5.2 이상을 요구하는 것, 설정 · URL 연결이 달라졌는지 확인(gap G-14) |
| Pillow 릴리스 노트 | ⚠️ https://pillow.readthedocs.io/en/stable/releasenotes/index.html (검색에 안 나옴) | **S1** — Python 3.12용 설치 파일이 나온 판과 제거된 API(gap §3). 이 사이트는 Pillow를 직접 호출하지 않아 영향은 적을 것으로 추정 |
| django-taggit · django-modelcluster 변경 내역 | ⚠️ PyPI 페이지에서 따라감: https://pypi.org/project/django-taggit/ · https://pypi.org/project/django-modelcluster/ | **S4** — 태그 · `ClusterTaggableManager` 동작이 바뀌었는지(gap G-26) |

## 3. 보안 · 검증 도구

| 도구 | 주소 | 쓰이는 단계 · 한 줄 설명 |
|---|---|---|
| pip-audit (PyPA) | ✅ https://pypi.org/project/pip-audit/ | **S0·S5** — 설치된 패키지의 알려진 취약점 수를 올리기 전후로 비교(`pip-audit` 또는 `-r requirements.txt`). 문제의 「취약점 100건」이 풀렸는지 확인하는 용도. 취약점 정보는 인터넷 연결이 필요하고, 악성 패키지는 못 잡는다 |
| Python 경고 켜기 | https://docs.djangoproject.com/en/6.0/releases/6.0/ 의 안내(`python -Wd`) ✅ | **S2·S5** — 지원 중단 경고를 보이게 해서 남은 옛 API를 찾는다(교안 부록의 `-Wa`와 같은 용도) |

## 4. 에이전트가 쓸 수 있는 것 (스킬 · MCP)

| 항목 | 주소 / 위치 | 판단 | 쓰이는 단계 · 한 줄 설명 |
|---|---|---|---|
| `upgrade-wagtail` 스킬 | 키트 안: `..\optional-skills\`(교안 3부에서 가져올 수 있다고 안내됨) · 소개 글 ✅ https://next.wagtail.org/blog/an-agent-skill-to-upgrade-your-wagtail-site/ · 원본 ✅ https://gist.github.com/thibaudcolas/d85d8931fa59c889c38fbb253aa6a60b | **쓰기 권장** | **S1~S2** — Wagtail 판 올리기 계획을 세우고 의존성 갱신까지 돕는 스킬(Wagtail 팀 구성원이 낸 것, MIT). 계획과 실행을 나눠 쓰고, 실행 결과는 우리 테스트로 확인 |
| Context7 MCP | ✅ https://github.com/upstash/context7 · 원격 서버 https://mcp.context7.com/mcp · 도구 `resolve-library-id` · `query-docs`(판마다 이름이 다를 수 있음) | **선택** | **S2~S4** — 라이브러리의 판별 문서를 질문 시점에 가져온다. 설치되어 있지 않음(이 세션 목록에 없음). 커뮤니티가 올린 문서라 정확성은 공식 문서와 대조 필요 |
| `wagtail-mcp` | ✅ https://pypi.org/project/wagtail-mcp/ | **권장하지 않음** | 실행 중인 사이트를 v3 API로 조작하는 **초기 프로토타입**(만든 이가 주의를 당부). 이관 작업(코드 이관)에는 맞지 않는다 |
| 공식 Wagtail MCP | 검색에서 **찾지 못함** | — | 없는 것으로 보고 위 공식 문서(`llms.txt`)를 대신 쓴다 |
| 이 세션에 연결된 MCP | claude-artifacts · claude.ai Docs/Data/Meetings · rea · claude-vscode | **관련 없음** | 언어 · 프레임워크 문서용 MCP는 없다. `rea`는 바이너리 역공학용이라 이번 이관에 쓰지 않는다 |

## 5. 쓰는 순서 제안

1. **S1 전에**: Upgrading Wagtail 표 → Django 6.0 노트 → `pip-audit`로 현재 취약점 수 기록(S0).
2. **S2**: `updatemodulepaths --diff`로 바뀔 곳을 미리 보고(⚠️ 범위 확인), 패널 · modeladmin · `Query`는 3.0 · 6.0 · 8.0 노트 기준으로 사람이 정한다.
3. **S3**: 마이그레이션 · StreamField는 DB 복사본으로 먼저. StreamField 문서는 필요가 확인된 뒤에만 쓴다.
4. **S4~S5**: 8.0(8.1) 노트의 「Upgrade considerations」를 처음부터 끝까지 한 번 읽고 gap.md와 대조 → `pip-audit` 재실행.

## 6. 한계

- 위 ✅ 표시는 「그 주소가 검색에 나왔다」는 뜻이다. 문서의 **세부 내용은 열어 읽지 않은 것이 많다**(특히 6.0 · 8.0 노트의 제거 목록, `updatemodulepaths`의 적용 범위). 단계 시작 전에 해당 절을 열어 확인해야 한다.
- Wagtail 8.1 전용 노트 · modelsearch 문서 · Pillow · debug-toolbar 변경 내역은 직접 못 찾아 ⚠️로 남겼다.
- 판별 URL(`v7.4`, `6.4` 등)은 검색 시점의 스냅샷이다. 현재 문서는 `stable` · `latest` 쪽으로 대조한다.
