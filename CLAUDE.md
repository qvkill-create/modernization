# CLAUDE.md — bakerydemo 현대화

## 목표
- 이 저장소(Wagtail 공식 예제 빵집 사이트, 2022-04-11 원본)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 한 번에 올린다.
- 유저가 쓰는 기능과 외부 연동 API(`/api/v2/`)는 **그대로** 둔다. 관리 화면(`/admin/`)은 범위 밖이다.
- 이번에 하지 않는 것: ☰ 메뉴 JS(jQuery · bootstrap) 교체, FontAwesome 교체, `requirements/production.txt` 올리기. (근거: `notes/decisions.md`)

## 실행 명령 (PowerShell, 저장소 맨 위 `modernize\bakerydemo`에서)
가상환경은 활성화하지 않고 경로로 부른다.

| 하는 일 | 명령 |
|---|---|
| 원본 앱 Python | `.\.venv\Scripts\python.exe` (Python 3.10 · Wagtail 2.16.3 — **수정 금지**) |
| 올릴 앱 Python | `.\.venv312\Scripts\python.exe` (Python 3.12.16 · Wagtail 8.1.1 · Django 6.1.4 — `requirements/base.txt`) |
| 서버 | `<앱 Python> manage.py runserver 8040` — 켜는 것은 사람이 한다 |
| 테스트 | `<앱 Python> manage.py test` |
| 점검 | `<앱 Python> manage.py check` · `makemigrations --check --dry-run` |
| 판 확인 | `<앱 Python> -m pip show wagtail django` |

## 폴더 규칙
| 폴더 | Claude가 하는 일 |
|---|---|
| `notes/` | 읽기·쓰기 가능. 요청·체크리스트·차이 분석·문제·결정 기록. `notes/before/`는 **읽기 전용**(원본 응답 기준값) |
| `harness/` | 읽기·쓰기 가능. 검증 기준과 규칙 파일 |
| `tests/` | 새 테스트는 만들 수 있다. 기대값 파일은 **한 번 확정한 뒤 수정 금지**(아래 공통 규칙) |
| `bakerydemo/` (앱 코드) | 4부 「올리기」 단계에서만, 맡긴 문제(`notes/problems.md`)의 범위 안에서 수정 |
| `.venv/`, `bakerydemodb` | **수정 금지**. 올리기는 새 가상환경과 DB 복사본에서 한다 |
| `requirements/` | 수정 전에 나에게 묻는다 |
| `.claude/` | 내가 시킨 때만 수정 |

## 공통 규칙
1. **목표 판으로 한 번에** 올린다. 판을 나눠 올리는 것은 내가 정할 때만(막혔을 때의 대안).
2. **테스트와 기대값은 고치지 않는다.** 테스트를 통과시키려고 기능 명세나 기대 결과를 바꾸지 않는다. 기대값이 틀렸다고 판단되면 고치지 말고 근거와 함께 알려 준다.
3. **커밋과 태그는 내가 한다.** `git commit` · `git tag` · `git push`를 하지 않는다.
4. DB 파일(`bakerydemodb`)에 `migrate`나 쓰기 작업을 하기 전에 복사본(`..\bakerydemodb.before`)이 있는지 확인한다. 없으면 멈추고 묻는다.
5. 이 저장소 밖의 파일을 수정하지 않는다. 설치는 새 가상환경에만 한다.
6. 추측과 확인한 것을 구분한다. 근거는 `파일:줄`이나 명령 출력으로 붙인다. 확인하지 못한 것은 「미확인」이라고 쓴다.
7. 의존성 · 설정을 고치는 중 이 규칙과 충돌하면 하던 일을 멈추고 나에게 묻는다.

## 기능 · 테스트 규칙
- **기능 ID**: `F-{DOMAIN}-{NNN}` (예: `F-BLOG-002`). **테스트 ID**: `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` (예: `T-BLOG-002-FUNC-001`). 대문자 영문 + 고정 3자리 숫자.
- DOMAIN: `MENU` `BLOG` `BREAD` `LOC` `SEARCH` `CONTACT` `API` `DATA`. TYPE: `FUNC` `REG` `INT`.
- ID는 저장소에서 유일하다. 파일 이동 · 함수 이름 변경에도 ID를 유지하고, 지운 ID를 다시 쓰지 않는다.
- 기능 명세는 `notes/FEATURE_CHECKLIST.md`가 기준이다. 테스트는 검증하는 기능 ID를 적고, 하나가 여러 기능을 검증하면 매핑을 따로 기록한다.
- 테스트는 **Given–When–Then**으로 쓰고, 내부 구현이 아니라 **밖에서 보이는 동작**(응답 · 화면 · DB 수)만 검증한다.
- 같은 흐름의 입력만 다른 경우는 파라미터화로 늘린다. 기대값은 「원본 사이트가 실제로 낸 값」이다(`notes/before/` 참고).
- Fixture · Factory · 파라미터화의 공통 기준과 기능–코드–테스트 매핑은 3부에서 `harness/`에 정한다. 만들기 전에 이미 있는 것을 먼저 재사용한다.

## 보고 형식
작업이 끝나면 이 순서로 짧게 쓴다.
1. **결론** — 한 문장(끝났다 / 막혔다 / 판단이 필요하다)
2. **근거** — 실행한 명령과 결과, `파일:줄`. 테스트는 통과 · 실패 · 실행하지 않은 것을 나눈다
3. **내가 판단할 것** — 선택지와 추천 하나. 없으면 「없음」
4. **바꾼 파일** — 목록과 이유

## 알아 둘 것
- 사이트 루트가 `/home/`이라 화면 주소에는 `/home`이 붙지 않는다(`/blog/` 등).
- 매장 영업 상태는 현재 시각에 따라 바뀐다. 테스트에서는 시각을 고정한다.
- 원본 서버는 포트 8040을 쓴다.
