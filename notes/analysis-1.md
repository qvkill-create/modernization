# 문제 1 원인 분석 — 상품 목록이 상품 수에 비례해 느려진다

분석만 했고 코드는 고치지 않았다. 근거는 직접 연 코드(파일:줄)와, 서버 `?sql=1` 패턴 표 · `harness/measure.py` 측정값이다.

## 1. 원인 — 왜 느린가

요청 `/products/` → `catalog/urls.py:9` → `catalog/views.py:27 product_list` → `templates/catalog/product_list.html` → `catalog/models.py` 순서로 따라갔다.

- 뷰는 상품 쿼리 하나만 만든다(`catalog/views.py:29`). 종류 · 재료 · 재고 · 리뷰를 미리 읽어 오지 않는다(`select_related` · `prefetch_related` 없음).
- 템플릿이 상품 한 줄마다 다음을 새로 읽는다. 반복문은 `templates/catalog/product_list.html:17`.

| 템플릿 줄 | 값 | 읽는 곳 | 상품 1개당 쿼리 |
|---|---|---|---|
| 20 | `product.category.name` | 종류를 따로 가져옴(`views.py:29`에 `select_related` 없음) | 1 |
| 23 | `product.ingredient_names` | `models.py:54` `self.ingredients.order_by("name")` — 새 쿼리 | 1 |
| 24 | `product.stock_total` | `models.py:62` `self.stocks.filter(...).aggregate(...)` — 새 쿼리 | 1 |
| 27 | `product.rating_summary` ×2 | `models.py:68` `self.reviews.filter(...).aggregate(...)` — 새 쿼리. 27줄에서 두 번 불러(`if`와 출력) 두 번 나간다 | 2 |
| | | 합계 | **5** |

- 고정 쿼리: 상품 목록 1 + 종류 필터 칸 1(`views.py:9 category_nav`) + 종류를 고른 경우 그 종류 1(`views.py:33`).
- 계산이 잰 숫자와 맞는다.
  - 케이크: 고정 3 + 20 × 5 = **103**
  - 식빵·하드빵: 고정 3 + 120 × 5 = **603**
  - 전체: 고정 2 + 600 × 5 = **3,002**
- 서버 `?sql=1` 패턴 표도 같다: 별점 40번 · 종류 20번 · 재료 20번 · 재고 20번 반복 + 고정 3개(케이크). 같은 모양의 쿼리가 행 수만큼 반복되는 N+1이다.

그래서 쿼리 수 = 5 × 상품 수 + 고정이고, 시간도 함께 늘어난다(7,840ms 부근 · 전체 목록).

## 2. 어떻게 고칠까 — 방법 두 가지 비교

| | 방법 A: 미리 읽어 두기(prefetch) | 방법 B: DB에서 한 번에 계산해 붙이기(annotate) |
|---|---|---|
| 내용 | 뷰에서 종류는 `select_related`, 재료 · 영업 매장 재고 · 보이는 리뷰는 `prefetch_related(Prefetch(..., to_attr=...))`로 상품 목록과 함께 읽는다. 모델의 세 속성은 미리 읽어 둔 값이 있으면 그걸 파이썬으로 계산하고, 없으면 지금처럼 쿼리한다 | 뷰에서 재고 합 · 리뷰 합 · 리뷰 수를 `annotate`로 붙이고, 재료는 따로 prefetch한다. 템플릿이 새 값을 읽도록 바꾼다 |
| 쿼리 수 | 고정 6개 이하(상품 1 + 재료 · 재고 · 리뷰 3 + 종류 필터 칸 1 + 선택 종류 1) | 고정 4~5개 |
| 바꾸는 파일 | `catalog/views.py` · `catalog/models.py` (2개) | `catalog/views.py` · `catalog/models.py` · `templates/catalog/product_list.html` (3개) |
| 업무 규칙 | R3 · R4 · R5의 계산이 모델 한 곳에 그대로 있다. 상품 상세의 별점도 같은 속성을 쓰므로 똑같이 보인다 | R3 가나다 3개 · R5 반올림(`ROUND_HALF_UP`)을 뷰나 템플릿에 다시 구현해야 한다. 계산이 두 곳이 되어 어긋나기 쉽다 |
| 위험 | 속성이 미리 읽은 값을 쓸 때 영업 매장 · 숨김 리뷰를 거르는 조건이 빠지면 R4 · R5가 깨진다 | R5의 반올림이 DB 평균 계산과 달라지기 쉽다(4.25 → 4.3) |

**추천: 방법 A.** 이유 — 바꾸는 파일이 2개로 적고, 규칙 계산(R3 · R4 · R5)이 모델 한 곳에 남아 화면 값이 그대로다. 미리 읽은 값이 없으면 기존 쿼리로 돌아가므로 같은 속성을 쓰는 상품 상세는 동작이 바뀌지 않는다.

제약 확인: 페이지를 나누지 않는다(제약 1) · 결과를 저장해 두지 않고 요청마다 읽는다(제약 2 · R7).

## 3. 영향 범위 — 바꿀 코드를 쓰는 곳

| 바꿀 코드 | 쓰는 곳(검색 결과) | 영향을 받는 기능 |
|---|---|---|
| `catalog/views.py` `product_list` | `catalog/urls.py:9` | 상품 목록 화면 전체(나열 순서 R2 · 판매 중지 숨김 R1 · 종류 선택) |
| `catalog/models.py` `Product.ingredient_names` | `templates/catalog/product_list.html:23` | 목록의 주요 재료 칸(R3) |
| `catalog/models.py` `Product.stock_total` | `templates/catalog/product_list.html:24` | 목록의 재고 칸(R4) |
| `catalog/models.py` `Product.rating_summary` | `templates/catalog/product_list.html:27` · **`templates/catalog/product_detail.html:21`** | 목록의 별점 칸(R5) · **상품 상세의 별점**(함께 영향받는 화면) |

- 상품 상세(`catalog/shop_views.py:19`)는 이 속성을 미리 읽은 값 없이 부르므로, 방법 A의 「없으면 지금처럼 쿼리한다」 경로가 상품 상세의 별점 값을 지킨다. 상세 별점은 테스트로 지켜야 한다.
- 영향을 받지 않는 것: `reservations/views.py:21`은 `select_related("category")`로 따로 읽고 위 속성을 쓰지 않는다. `catalog/home.html`은 `category_nav`만 쓴다.
- 지킬 기능 후보: R1 · R2 · R3 · R4 · R5 · R6 · R7 · G1(쿼리 수) + **새로 알게 된 것: 상품 상세의 별점**(내 체크리스트 `notes/keep-1.md`에 아직 없다).

## 4. 건드리지 않을 파일

- `templates/catalog/product_list.html` — 방법 A는 템플릿을 바꾸지 않는다(속성 이름 그대로 쓴다)
- `catalog/shop_views.py` · `templates/catalog/product_detail.html` — 상품 상세. 읽기만 한다
- `reservations/` · 회원가(`show_member_price`) 관련 — 다른 요청(문제 2 · 3)
- `catalog/seeding.py` · `bakery/diagnostics.py` · `harness/**/*.py` · `docs/` · 테스트 도구 — 고치지 않는 파일

## 5. 직접 확인하지 못한 것 (추측)

- 방법 A의 쿼리 수 6개는 코드를 읽고 센 값이다. 고치지 않았으므로 측정하지 않았다(4단계에서 `check.py 1 --label after`로 확인).
- 종류 · 식빵 목록의 고정 쿼리가 2~3인 이유는 코드로 확인했다(선택한 종류를 가져오는 쿼리 1개 차이).
