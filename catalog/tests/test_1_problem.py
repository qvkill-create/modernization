"""문제 1 상품 목록 — 재현 테스트. 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다.

G1 목록을 여는 쿼리 수가 상품 수와 무관하다(상품 5개와 25개에서 같고 8개 이하).
데이터는 모양이 서로 다른 상품을 섞는다: 재료 · 재고 · 리뷰가 하나도 없는 상품, 개수가 다른 상품,
휴업 매장에만 재고가 있는 상품, 숨김 리뷰만 있는 상품. (균일한 데이터는 빈 값에서 기존 쿼리로 되돌아가는 실수를 못 잡는다)
"""

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from catalog.tests.factories import make_category, make_product, make_store

MAX_QUERIES = 8
SIZES = (5, 25)


def make_shaped_product(i, category, open_stores, closed_store):
    """번호 i에 따라 네 가지 모양 중 하나로 상품을 만든다(상품이 4개 이상이면 네 모양이 모두 있다)."""
    name = f"혼합 상품 {i:03d}"
    shape = i % 4
    if shape == 0:  # 재료 · 재고 · 리뷰가 모두 없다
        return make_product(name, category)
    if shape == 1:  # 재료 1 · 재고 1 · 리뷰 1
        return make_product(name, category, ingredients=["밀가루"], stocks=[(open_stores[0], 2)], reviews=[4])
    if shape == 2:  # 재료 5 · 재고 3(영업 2 + 휴업 1) · 리뷰 4(숨김 1)
        return make_product(
            name, category,
            ingredients=["밀가루", "버터", "설탕", "달걀", f"재료{i}"],
            stocks=[(open_stores[0], 1), (open_stores[1], 2), (closed_store, 9)],
            reviews=[5, 4, 3, (1, True)],
        )
    # 재료 3 · 휴업 매장에만 재고 · 숨김 리뷰만
    return make_product(name, category, ingredients=["우유", "소금", "이스트"], stocks=[(closed_store, 4)], reviews=[(2, True)])


def query_count(client, url):
    """주소를 한 번 열 때 나간 쿼리 수."""
    with CaptureQueriesContext(connection) as captured:
        response = client.get(url)
    assert response.status_code == 200, f"{url} 응답 {response.status_code}"
    return len(captured)


class ProductListQueryCountTests(TestCase):
    def counts_for(self, url):
        """같은 DB에 상품을 5개, 이어서 25개로 늘리며 그때마다 url을 한 번 열어 쿼리 수를 잰다."""
        category = make_category("케이크", "cake", 1)
        open_stores = [make_store("본점"), make_store("강남점")]
        closed_store = make_store("수원점", is_open=False)
        counts, made = {}, 0
        for size in SIZES:
            for i in range(made, size):
                make_shaped_product(i, category, open_stores, closed_store)
            made = size
            counts[size] = query_count(self.client, url)
        return counts

    def check(self, counts, where):
        small, large = counts[SIZES[0]], counts[SIZES[1]]
        self.assertEqual(
            small, large,
            f"{where}: 상품 {SIZES[0]}개 → 쿼리 {small}개, 상품 {SIZES[1]}개 → 쿼리 {large}개({large - small}개 증가)",
        )
        self.assertLessEqual(large, MAX_QUERIES, f"{where}: 상품 {SIZES[1]}개 → 쿼리 {large}개(정답 {MAX_QUERIES}개 이하)")

    # G1 목록을 여는 쿼리 수가 상품 수와 무관하다
    def test_g1_all_list_query_count_does_not_grow(self):
        self.check(self.counts_for("/products/"), "전체 목록")

    # G1 목록을 여는 쿼리 수가 상품 수와 무관하다
    def test_g1_category_list_query_count_does_not_grow(self):
        self.check(self.counts_for("/products/?category=cake"), "종류 선택 목록")
