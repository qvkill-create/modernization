# 문제 2 코드 리뷰 — 회원가 (review-diff, 이 대화를 모르는 읽기 전용 리뷰어)

대상: `baseline-2` 이후 바뀐 `catalog/templatetags/member.py` · `catalog/shop_views.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html`. 리뷰어는 `git diff baseline-2` · `git status`로 바뀐 줄을 읽고 `check.py 2`를 한 번 돌려 근거로 썼다.

## 확인한 결과

| 구분 | 결과 | 근거 |
|---|---|---|
| 범위 | 지켰다 | `git status`에 「바꿀 파일」 4개만 나온다. 테스트 · `harness/` · `bakery/settings.py`(할인율 값, 제약 3) · seed는 그대로다 |
| 기능 | 지켰다 | `[영향 범위]` 바꿀 코드 5곳 · 영향 기능 6개 · 테스트 없는 기능 0개, `[회귀 테스트] 4개 중 4개 통과`(P1~P4) |
| 요청 | 채웠다 | `[재현 테스트] 3개 중 3개 통과`(C1 · G1 5/5 · G2 설정 참조 1곳 · 하드코딩 0곳). 장바구니 · 주문 · 상세가 `price_for_tier` 하나를 쓰고, 배너는 10%일 때 기존 문구 그대로라 제약 4도 지킨다 |

## 지적

### 필수 수정

없음

### 참고

| 위치 | 내용 | 고칠 방법 |
|---|---|---|
| `catalog/templatetags/member.py:21-22` | `rate == 0`이면 정가를 돌려주는 분기가 있어야 일반 등급 2,995원이 2,990원으로 깎이지 않는다(P1 테스트 3개가 지킨다). 의미가 「등급」이 아니라 「rate == 0」에 묶여 있어 운영팀이 골드를 0%로 두면 골드도 정가가 되는데, 규칙상 맞다 | 조치 불필요 |
| `catalog/shop_views.py:7` · `catalog/context_processors.py:3` | 뷰와 context processor가 템플릿태그 모듈의 함수를 가져다 쓴다. 필터 이름이나 시그니처를 바꾸면 뷰 세 곳과 `product_list.html:22`가 함께 영향받는다. 순환 import는 없다 | 지금은 장점(계산이 한 곳). 나중에 정리하면 `catalog/pricing.py` 같은 중립 모듈로 옮긴다(파일 5개 — 이번 범위 밖) |
| `catalog/templatetags/member.py:15` | `MEMBER_DISCOUNT_RATES[tier]`는 등급 값이 `basic` · `gold`가 아니면 `KeyError`가 난다. 지금은 `set_tier`의 `if tier in TIERS` 검증이 막아 도달하기 어렵다(추측: 세션을 직접 변조하지 않는 한) | 방어를 넣는다면 `.get(tier, 0)`. 필수는 아님 |
