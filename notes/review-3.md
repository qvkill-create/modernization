# 문제 3 코드 리뷰 — 픽업 예약 (review-diff, 이 대화를 모르는 읽기 전용 리뷰어)

대상: `baseline-3` 이후 바뀐 `reservations/views.py`. 리뷰어는 `git diff baseline-3` · `git status`로 바뀐 줄을 읽고 `check.py 3`을 한 번 돌려 근거로 썼다.

## 확인한 결과

| 구분 | 결과 | 근거 |
|---|---|---|
| 범위 | 지켰다 | `git status`에 `reservations/views.py` 한 줄뿐(`git diff baseline-3 --stat` 1개 파일 +5/−2). 테스트 · `harness/` · seed · `settings.py` · `models.py` · `status.py` · 템플릿은 diff에 없다 |
| 기능 | 지켰다 | `[영향 범위]` 바꿀 코드 9곳 · 영향 기능 9개 · 테스트 없는 기능 0개, `[회귀 테스트] 7개 중 7개 통과`. 문구 · 숫자 · `if/elif` 순서(수량 → 날짜 → 휴무 → 영업시간 → 2시간 → 한도)와 저장 · 알림 코드는 diff에 없다 |
| 요청 | 채웠다 | `[재현 테스트] 2개 중 2개 통과`(C1 휴무 요일 · C2 하루 한도). 휴무는 `pickup_date.weekday()`(월=0)로 설정 `closed_weekday`와 기준이 같아졌고, 한도는 서울 시각 하루 범위 합계로 바뀌었다 |

코드로 직접 확인한 것:

- 요일은 서울 시각 기준 `datetime.date`에서 구하므로 UTC 변환으로 하루가 어긋나지 않는다.
- 하루 범위는 서울 자정(`day_start`)부터 24시간(`day_end`, 끝은 제외)이다. `TIME_ZONE = "Asia/Seoul"` · `USE_TZ = True` · 서머타임 없음이라 `+1일`은 항상 24시간이고, `pickup_at`을 만드는 방식(44줄)과 기준이 같다.
- 다른 날의 예약은 세지 않고 같은 날 다른 시각은 더한다(업무 규칙 E8 · E9와 같다).

## 지적

### 필수 수정

없음

### 참고

| 위치 | 내용 | 고칠 방법 |
|---|---|---|
| `reservations/views.py:51` | 줄 끝 주석 `# 월=0 … 일=6`은 동작과 무관하다(스타일) | 조치 불필요 |
| 리뷰어의 한계 | 리뷰어는 `--label after`를 돌리지 않아 `[범위]` 줄을 직접 보지 않았고, 화면에서 눌러 본 결과도 없다(git으로는 확인) | `check.py 3 --label after`의 `[범위]` 줄과 브라우저 확인으로 보완한다 |
