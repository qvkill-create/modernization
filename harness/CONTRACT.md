# 검증 기준 (CONTRACT) — bakerydemo 현대화

올리기가 끝났다고 말하려면 이 한 장의 **완료 기준**이 모두 참이어야 한다. 근거 문서: `notes/problems.md`(문제 P-1~P-12), `notes/FEATURE_CHECKLIST.md`(기능 F-ID), `notes/gap.md`, `notes/decisions.md`. 규칙: `CLAUDE.md`.
명령은 PowerShell, `modernize\bakerydemo`에서. `$new = .\.venv312\Scripts\python.exe` (4부에서 만든다), `$old = .\.venv\Scripts\python.exe` (원본, 수정 금지).

## 1. 목표 — 올리기가 끝나면 참이 되는 것 (판 번호로)

| 항목 | 목표 | 확인 |
|---|---|---|
| Python | 3.12.x | `& $new --version` |
| Wagtail | 8.1.x | `& $new -m pip show wagtail` |
| Django | 6.x (Wagtail 8.1이 지원하는 판) | `& $new -m pip show django` |
| 의존성 충돌 | 없음 | `& $new -m pip check` → `No broken requirements found` |
| 앱 점검 | 오류 없음 | `& $new manage.py check` → `no issues` |
| 빠진 마이그레이션 | 없음 | `& $new manage.py makemigrations --check --dry-run` → `No changes detected` |
| `wagtail.core` · `edit_handlers` · `*Panel`(Stream/ImageChooser/SnippetChooser) · `contrib.modeladmin` | 소스·설정에 남지 않음(마이그레이션 import는 경로만 수정) | `Select-String -Path bakerydemo -Pattern "wagtail\.core","edit_handlers","StreamFieldPanel","ImageChooserPanel","SnippetChooserPanel","contrib\.modeladmin" -Recurse` → 0건 |

## 2. 유지할 기능 — 줄마다 4부에서 테스트가 붙는다

기대 결과의 세부 값(원본 사이트가 실제로 낸 값)은 `notes/FEATURE_CHECKLIST.md`의 같은 ID와 `notes/before/`의 저장본이 기준이다. 테스트 ID는 `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`로 아래 열에 채운다.

| 기능 ID | 한 줄 | 테스트 ID | 상태 |
|---|---|---|---|
| F-MENU-001~006 | 홈 · 상단 메뉴 4개 · 갤러리 · 소개 · 404 · 검색 상자 | | 미작성 |
| F-MENU-003 | ☰ 메뉴가 좁은 화면에서 열린다 — **자동 테스트로 못 봄. 속성·JS 파일 로드만 테스트, 열림은 브라우저 수동 확인** | | 미작성 |
| F-BLOG-001~005 | 글 6건의 게시일 내림차순 · 태그 8개 · 태그별 글과 **원본 순서(B-1)** · 없는 태그 302 · 글 상세 | | 미작성 |
| F-BREAD-001~004 | 빵 11개 · 원산지/종류(줄바꿈 포함 값) · 빈 값 생략 · 12개 쪽 경계 | | 미작성 |
| F-LOC-001~005 | 매장 6곳 · 영업시간 · 영업 상태 문구(**시각 고정**) · 경계 · 좌표 | | 미작성 |
| F-SEARCH-001~007 | `bread` · `yeast` · 결과 없음 · 빈 검색어 · 매장 검색(B-4) · 쪽 나눔 · 검색어 기록 | | 미작성 |
| F-CONTACT-001~004 | 입력칸 · 정상 제출 `Thanks!` · 잘못된 제출 · 저장과 메일 | | 미작성 |
| F-API-001~005 | pages `total_count` 30(20/10 쪽) · `detail_url`이 `localhost:8000` · images 37 · documents 0 · `limit=50` → 400 | | 미작성 |
| F-DATA-001~005 | 페이지 31 · 이미지 37 · 모두 공개 · 경로·제목 · 마이그레이션 일치 | | 미작성 |

원본이 아직 확정하지 못한 것(착수 전에 응답으로 확정): F-SEARCH-005(매장 검색어), F-BLOG-004(안내 메시지 문구), F-CONTACT-003(오류 문구).

## 3. 완료 기준 — 내가 돌릴 명령과 기대 결과

| # | 기준 | 명령 | 기대 |
|---|---|---|---|
| C-1 | 목표 판 | 1장의 표 | 모두 참 |
| C-2 | 기능 테스트 | `& $new manage.py test` | 모두 통과 · **테스트 수가 기준점 때보다 줄지 않음** · 건너뜀 0 |
| C-3 | 지원 중단 경고 | `& $new -Wa manage.py test` | 경고를 읽고 「고침 / 남김(까닭을 `decisions.md`에)」로 나눔. 남긴 것만 허용 |
| C-4 | 화면 · API가 원본과 같다 | 새 서버(8040)에서 `notes/before/`와 같은 요청을 다시 받아 비교 | 아래 4장의 「비교에서 뺄 것」을 제외하고 같다 |
| C-5 | DB 데이터 | 올린 DB로 Page · Image 수와 경로 · 제목 · `live` 조회 | 페이지 **31** · 이미지 **37** · 경로 · 제목 · 공개 상태가 올리기 전과 같다 |
| C-6 | 보호 대상 무사 | `& $old harness\check_guard.py check --tag <기대값 기준점 태그>` | 실패 0 (단, DB는 올린 뒤에는 의도적으로 달라지므로 올리기 단계에서는 `..\bakerydemodb.before`와 비교) |
| C-7 | 기준점과 결과가 커밋됨 | `git log --oneline` · `git tag` · `git status` | 기준점 태그와 올린 커밋이 있고 남은 변경 없음 |
| C-8 | 보안 | `pip-audit` (또는 `-r requirements/base.txt`) 전후 비교 | 알려진 취약점 수가 올리기 전보다 **줄었고**, 남은 것은 목록과 까닭을 `decisions.md`에 적음 |
| C-9 | ☰ 메뉴 수동 확인 | 브라우저에서 창을 좁혀 ☰를 눌러 본다 | 열리고 닫힌다 |

## 4. 비교에서 뺄 것 (원본과 달라도 되는 값)

- 문의 폼의 `csrfmiddlewaretoken` 값
- 매장 영업 상태 문구 — 시각 고정 테스트로만 비교한다(화면 비교에서는 제외)
- API의 `detail_url` · `html_url`은 `http://127.0.0.1:8000/…` 그대로여야 한다(설정값). 달라지면 판단하고 기록

## 5. 변경 범위

| 구분 | 대상 |
|---|---|
| **고쳐도 된다**(올리기 단계, 맡긴 P-번호 범위 안) | `bakerydemo/**`의 앱 코드와 설정, `bakerydemo/*/migrations/*.py`의 **import 경로만**, `requirements/base.txt`, `manage.py`·`wsgi.py` |
| **먼저 묻는다** | `requirements/` 그 밖, `CLAUDE.md`, `.claude/**`, 새 마이그레이션 파일 만들기 |
| **고치지 않는다** | `.venv/**`(원본), `bakerydemodb`(원본 DB), `notes/before/**`, `tests/expected/**`(기준점 이후), `requirements/production.txt`, 템플릿 · JS · CSS · 이미지(이번 범위 밖, P-12는 확인만), 관리 화면(`/admin/`) 동작 |
| **새로 만든다** | `.venv312/`, 올릴 DB는 `..\bakerydemodb.before`에서 복사한 사본, `tests/**`, `harness/**`, `notes/**` |

## 6. 단계마다 지키는 게이트

단계 하나를 끝내고 다음으로 넘어가기 전에 모두 통과해야 한다. 하나라도 실패하면 멈추고 원인부터 묻는다(`/diagnosing-bugs` · `/analyze-cause`).

1. `& $old harness\check_guard.py check [--tag …]` → 실패 0 (또는 의도한 변화만, 까닭 기록)
2. 이번 단계가 바꾼 파일 목록: `git diff --stat`과 `git status` — 5장 「고쳐도 된다」 밖이 없다
3. 영향 범위의 테스트 실행(`FEATURE_CHECKLIST.md`의 「관련 소스」로 고른다). 영향이 불확실하면 **전체 테스트**
4. 단계 끝에 보고(`CLAUDE.md` 「보고 형식」) — 통과 · 실패 · 실행하지 않은 것 · 바꾼 파일 · 남은 위험

최종 병합 전에는 **전체 회귀 테스트**를 돌린다.

## 7. 테스트와 기대값 규칙

- 기대값의 출처는 `notes/before/`와 `FEATURE_CHECKLIST.md`다. 새 판의 출력을 보고 기대값을 맞추지 않는다.
- 새 판이 원본의 버그를 고쳐 결과가 달라지면 **기대값을 임의로 바꾸지 않는다.** 두 길 중 사람이 고른다: ① 원본 동작을 재현한다 ② 기대값을 고친다(까닭을 `decisions.md`에 기록).
- 기대값 파일 위치는 `tests/expected/**`. 이 폴더는 **ask → deny 전환 시점**을 따른다(아래).

### 기대값 deny 전환 (권한 파일)
1. 기능 고정 단계: `tests/**`는 `ask`(지금 상태). 기대값 파일을 만든다.
2. 모든 기능 테스트가 지금 판(`$old`)에서 통과하고, 일부러 깬 버그마다 FAIL이 뜬 것을 확인한다.
3. **사람이** 테스트를 커밋하고 기준점 태그를 단다(예: `legacy-tests`).
4. 그 뒤에 `.claude/settings.json`의 `deny`에 `Edit(tests/expected/**)` · `Write(tests/expected/**)`를 더하고, `check_guard.py init --force`로 기준을 다시 쓴다.
5. 이후 `check_guard.py check --tag legacy-tests`가 기대값 변경을 잡는다.

## 8. 막혔을 때의 대안 (교안 4부)

실패가 많아 원인을 가릴 수 없으면 기준점으로 돌아가 **판을 나눠 올린다**(순서는 Wagtail 문서의 지원 표로). 이때 `/upgrade-wagtail`을 쓸 수 있으나, 브랜치와 커밋은 하지 않게 지시한다. DB는 복사해 둔 파일로 되돌린다(`Copy-Item ..\bakerydemodb.before bakerydemodb -Force`).

## 9. 올리기 착수 전 체크 (사람)

- [ ] 서버를 끈다 → `Copy-Item bakerydemodb ..\bakerydemodb.before` → 해시가 `harness/guard-baseline.json`과 같은지 확인
- [ ] 하네스 커밋 + 태그(예: `harness-ready`)
- [ ] 기능 테스트 작성 → 지금 판에서 통과 → 일부러 깨 보기 → 커밋 + 태그(`legacy-tests`) → 위 7장 전환
- [ ] `check_guard.py check --tag legacy-tests` 실패 0
- [ ] `.venv312` 생성, 그 뒤 4부 「한 번에 올리기」 시작

## 10. 초안에서 확정이 필요한 것

- 목표 Django는 6.0인지 6.1인지(Wagtail 8.1 지원 표 확인 필요, `notes/UPGRADE_RESOURCES.md`)
- C-3의 지원 중단 경고 허용 기준(고침/남김 비율)
- C-8의 「줄었다」를 숫자로 정할지(`pip-audit` 출력 형식 확인 후)
- 원본 `.venv`로 테스트를 돌릴 때의 권한: 지금 allow는 `.venv312`의 `manage.py test`뿐이라 기준점 단계의 `$old manage.py test`는 사람에게 묻는다
