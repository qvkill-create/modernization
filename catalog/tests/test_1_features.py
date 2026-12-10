"""문제 1 상품 목록 — 회귀 테스트(지킬 기능). 고치기 전과 후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-1.md)으로 계산한 값이다. 지금 화면 값을 베끼지 않는다.
데이터는 notes/keep-1.md 「정답 데이터셋」(입력 → 정답)대로 작게 만든다.
"""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows

LIST = "/products/"


def rows_of(client, url=LIST):
    return read_rows(client.get(url).content)


class ProductListFeatureTests(TestCase):
    # ---------- R1 ----------
    # R1 판매 중인 상품만 목록에 보인다
    def test_r1_only_active_products_shown(self):
        cake = make_category("케이크", "cake", 1)
        for i in range(5):
            make_product(f"판매 상품 {i}", cake)
        make_product("판매 중지 상품", cake, is_active=False)
        shown = names(rows_of(self.client))
        self.assertEqual(len(shown), 5, f"판매 중 5개 + 판매 중지 1개 → 목록 {len(shown)}줄(정답 5줄)")
        self.assertNotIn("판매 중지 상품", shown, "판매 중지 상품이 목록에 보인다")

    # ---------- R2 ----------
    # R2 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_category_order_then_name_order(self):
        bread = make_category("식빵", "bread", 2)  # 종류 순서가 뒤인 종류를 먼저 등록한다
        cake = make_category("케이크", "cake", 1)
        make_product("우유 식빵", bread)
        make_product("호두 롤", cake)
        make_product("녹차 롤", cake)
        self.assertEqual(
            names(rows_of(self.client)),
            ["녹차 롤", "호두 롤", "우유 식빵"],
            "정답: 케이크(1) 녹차 롤, 호두 롤 → 식빵(2) 우유 식빵",
        )

    # ---------- R3 ----------
    # R3 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients_three_or_fewer(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료 셋", cake, ingredients=["파프리카", "귤", "당근"])  # 가나다순과 다르게 넣는다
        shown = by_name(rows_of(self.client))["재료 셋"]["ingredients"]
        self.assertEqual(shown, "귤, 당근, 파프리카", f"재료 3개 → 「{shown}」(정답 「귤, 당근, 파프리카」, 「외 0개」가 붙으면 안 된다)")

    # R3 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients_four_adds_rest_count(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료 넷", cake, ingredients=["우유", "사과", "바나나", "딸기"])
        shown = by_name(rows_of(self.client))["재료 넷"]["ingredients"]
        self.assertEqual(shown, "딸기, 바나나, 사과 외 1개", f"재료 4개 → 「{shown}」(정답 「딸기, 바나나, 사과 외 1개」)")

    # R3 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_ingredients_five_sorted_with_rest_count(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료 다섯", cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        shown = by_name(rows_of(self.client))["재료 다섯"]["ingredients"]
        self.assertEqual(shown, "달걀, 밀가루, 버터 외 2개", f"재료 5개 → 「{shown}」(정답 「달걀, 밀가루, 버터 외 2개」)")

    # R3 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_no_ingredients_is_blank(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재료 없음", cake)
        shown = by_name(rows_of(self.client))["재료 없음"]["ingredients"]
        self.assertEqual(shown, "", f"재료 0개 → 「{shown}」(정답: 빈 칸)")

    # ---------- R4 ----------
    # R4 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_sums_only_open_stores(self):
        cake = make_category("케이크", "cake", 1)
        main, gangnam, suwon = make_store("본점"), make_store("강남점"), make_store("수원점", is_open=False)
        make_product("재고 합계", cake, stocks=[(main, 3), (gangnam, 4), (suwon, 10)])
        shown = by_name(rows_of(self.client))["재고 합계"]["stock"]
        self.assertEqual(shown, "7개", f"영업 3개 · 4개 + 휴업 10개 → 「{shown}」(정답 「7개」)")

    # R4 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_closed_store_only_is_soldout(self):
        cake = make_category("케이크", "cake", 1)
        suwon = make_store("수원점", is_open=False)
        make_product("휴업만", cake, stocks=[(suwon, 5)])
        shown = by_name(rows_of(self.client))["휴업만"]["stock"]
        self.assertEqual(shown, "품절", f"휴업 매장에만 재고 5개 → 「{shown}」(정답 「품절」)")

    # R4 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_no_stock_rows_is_soldout(self):
        cake = make_category("케이크", "cake", 1)
        make_product("재고 정보 없음", cake)
        shown = by_name(rows_of(self.client))["재고 정보 없음"]["stock"]
        self.assertEqual(shown, "품절", f"재고 정보 없음 → 「{shown}」(정답 「품절」)")

    # R4 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_zero_and_one_boundary(self):
        cake = make_category("케이크", "cake", 1)
        main = make_store("본점")
        make_product("영업 0개", cake, stocks=[(main, 0)])
        make_product("영업 1개", cake, stocks=[(main, 1)])
        rows = by_name(rows_of(self.client))
        self.assertEqual(rows["영업 0개"]["stock"], "품절", f"영업 매장 재고 0개 → 「{rows['영업 0개']['stock']}」(정답 「품절」)")
        self.assertEqual(rows["영업 1개"]["stock"], "1개", f"영업 매장 재고 1개 → 「{rows['영업 1개']['stock']}」(정답 「1개」)")

    # R4 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_not_inflated_by_reviews(self):
        cake = make_category("케이크", "cake", 1)
        main, gangnam = make_store("본점"), make_store("강남점")
        make_product("리뷰 많은 상품", cake, stocks=[(main, 3), (gangnam, 4)], reviews=[4, 5, 3])
        shown = by_name(rows_of(self.client))["리뷰 많은 상품"]["stock"]
        self.assertEqual(shown, "7개", f"영업 3개 · 4개 + 리뷰 3개 → 「{shown}」(정답 「7개」, 리뷰 수만큼 부풀면 안 된다)")

    # ---------- R5 ----------
    # R5 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_average_excludes_hidden_and_rounds_half_up(self):
        cake = make_category("케이크", "cake", 1)
        make_product("별점 상품", cake, reviews=[4, 4, 5, 4, (1, True)])
        shown = by_name(rows_of(self.client))["별점 상품"]["rating"]
        self.assertEqual(shown, "4.3 (4)", f"보이는 리뷰 4 · 4 · 5 · 4점 + 숨김 1점 → 「{shown}」(정답 「4.3 (4)」, 평균 4.25는 올림)")

    # R5 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_no_reviews(self):
        cake = make_category("케이크", "cake", 1)
        make_product("리뷰 없음", cake)
        shown = by_name(rows_of(self.client))["리뷰 없음"]["rating"]
        self.assertEqual(shown, "리뷰 없음", f"리뷰 0개 → 「{shown}」(정답 「리뷰 없음」)")

    # R5 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_only_hidden_reviews_is_no_reviews(self):
        cake = make_category("케이크", "cake", 1)
        make_product("숨김만", cake, reviews=[(2, True)])
        shown = by_name(rows_of(self.client))["숨김만"]["rating"]
        self.assertEqual(shown, "리뷰 없음", f"숨김 리뷰만 1개 → 「{shown}」(정답 「리뷰 없음」)")

    # R5 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_single_review(self):
        cake = make_category("케이크", "cake", 1)
        make_product("리뷰 하나", cake, reviews=[5])
        shown = by_name(rows_of(self.client))["리뷰 하나"]["rating"]
        self.assertEqual(shown, "5.0 (1)", f"리뷰 1개(5점) → 「{shown}」(정답 「5.0 (1)」)")

    # ---------- R6 ----------
    # R6 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        cake = make_category("케이크", "cake", 1)
        make_product("링크 상품", cake, slug="cake-001")
        row = by_name(rows_of(self.client))["링크 상품"]
        self.assertEqual(row["href"], "/products/cake-001/", f"이름 링크 → 「{row['href']}」(정답 「/products/cake-001/」)")
        detail = self.client.get(row["href"])
        self.assertEqual(detail.status_code, 200, f"상세 화면 응답 {detail.status_code}(정답 200)")
        self.assertIn("링크 상품", detail.content.decode("utf-8"), "상세 화면에 상품 이름이 없다")

    # ---------- R7 ----------
    # R7 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다(결과를 저장해 두지 않는다 — 제약 2)
    def test_r7_stock_change_shows_on_next_request(self):
        cake = make_category("케이크", "cake", 1)
        main, gangnam = make_store("본점"), make_store("강남점")
        product = make_product("바뀌는 재고", cake, stocks=[(main, 3), (gangnam, 4)])
        before = by_name(rows_of(self.client))["바뀌는 재고"]["stock"]
        self.assertEqual(before, "7개", f"처음 요청 → 「{before}」(정답 「7개」)")
        Stock.objects.filter(product=product, store=main).update(quantity=8)
        after = by_name(rows_of(self.client))["바뀌는 재고"]["stock"]
        self.assertEqual(after, "12개", f"본점 재고 3 → 8로 바꾼 뒤 새로 고침 → 「{after}」(정답 「12개」, 예전 화면을 보이면 안 된다)")

    # R7 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다(결과를 저장해 두지 않는다 — 제약 2)
    def test_r7_review_change_shows_on_next_request(self):
        cake = make_category("케이크", "cake", 1)
        product = make_product("바뀌는 리뷰", cake)
        first = by_name(rows_of(self.client))["바뀌는 리뷰"]["rating"]
        self.assertEqual(first, "리뷰 없음", f"처음 요청 → 「{first}」(정답 「리뷰 없음」)")
        review = Review.objects.create(product=product, rating=5)
        added = by_name(rows_of(self.client))["바뀌는 리뷰"]["rating"]
        self.assertEqual(added, "5.0 (1)", f"5점 리뷰를 더하고 새로 고침 → 「{added}」(정답 「5.0 (1)」)")
        Review.objects.filter(pk=review.pk).update(is_hidden=True)
        hidden = by_name(rows_of(self.client))["바뀌는 리뷰"]["rating"]
        self.assertEqual(hidden, "리뷰 없음", f"그 리뷰를 숨김으로 바꾸고 새로 고침 → 「{hidden}」(정답 「리뷰 없음」)")

    # ---------- C1 ~ C7 ----------
    # C1 상품 종류 칸에 그 상품의 종류 이름이 보인다
    def test_c1_category_column_shows_category_name(self):
        cake, bread = make_category("케이크", "cake", 1), make_category("식빵", "bread", 2)
        make_product("케이크 상품", cake)
        make_product("식빵 상품", bread)
        rows = by_name(rows_of(self.client))
        self.assertEqual(rows["케이크 상품"]["category"], "케이크", f"케이크 상품의 종류 칸 → 「{rows['케이크 상품']['category']}」(정답 「케이크」)")
        self.assertEqual(rows["식빵 상품"]["category"], "식빵", f"식빵 상품의 종류 칸 → 「{rows['식빵 상품']['category']}」(정답 「식빵」)")

    # C2 종류를 고르면 그 종류의 판매 중인 상품만 보이고, 없는 종류는 404다
    def test_c2_category_filter_and_unknown_category(self):
        cake, bread = make_category("케이크", "cake", 1), make_category("식빵", "bread", 2)
        make_product("케이크 가", cake)
        make_product("케이크 나", cake)
        make_product("케이크 중지", cake, is_active=False)
        make_product("식빵 가", bread)
        make_product("식빵 나", bread)
        shown = names(rows_of(self.client, "/products/?category=cake"))
        self.assertEqual(shown, ["케이크 가", "케이크 나"], f"케이크를 고르면 → {shown}(정답: 판매 중인 케이크 2줄만)")
        status = self.client.get("/products/?category=nope").status_code
        self.assertEqual(status, 404, f"없는 종류 → 응답 {status}(정답 404)")

    # C3 목록 위의 개수와 종류 필터의 개수는 판매 중인 상품만 센다
    def test_c3_counts_count_only_active_products(self):
        cake, bread = make_category("케이크", "cake", 1), make_category("식빵", "bread", 2)
        make_product("케이크 가", cake)
        make_product("케이크 나", cake)
        make_product("케이크 중지", cake, is_active=False)
        for i in range(3):
            make_product(f"식빵 {i}", bread)
        html = self.client.get(LIST).content.decode("utf-8")
        total = re.search(r'id="row-count">(\d+)개', html)
        self.assertIsNotNone(total, "목록 위의 「N개」가 없다")
        self.assertEqual(total.group(1), "5", f"판매 중 5개 + 판매 중지 1개 → 목록 위 「{total.group(1)}개」(정답 「5개」)")
        self.assertEqual(len(read_rows(html)), 5, "목록 위의 개수와 줄 수가 다르다(정답 5줄)")
        self.assertIn("케이크 (2)", html, "종류 필터 「케이크 (2)」가 없다(판매 중지는 세지 않는다)")
        self.assertIn("식빵 (3)", html, "종류 필터 「식빵 (3)」이 없다")

    # C4 판매 중인 상품은 페이지를 나누지 않고 한 화면에 모두 보인다(제약 1)
    def test_c4_all_active_products_on_one_page(self):
        cake = make_category("케이크", "cake", 1)
        for i in range(25):
            make_product(f"상품 {i:02d}", cake)
        html = self.client.get(LIST).content.decode("utf-8")
        shown = len(read_rows(html))
        self.assertEqual(shown, 25, f"판매 중 25개 → 한 화면에 {shown}줄(정답 25줄, 페이지를 나누면 안 된다)")
        self.assertNotIn("page=", html, "다음 페이지로 가는 링크가 있다(페이지를 나누면 안 된다)")

    # C5 정가가 천 단위 쉼표와 「원」으로 보인다
    def test_c5_price_format(self):
        cake = make_category("케이크", "cake", 1)
        make_product("비싼 케이크", cake, price=21500)
        make_product("작은 케이크", cake, price=4350)
        rows = by_name(rows_of(self.client))
        self.assertEqual(rows["비싼 케이크"]["price"], "21,500원", f"정가 21500 → 「{rows['비싼 케이크']['price']}」(정답 「21,500원」)")
        self.assertEqual(rows["작은 케이크"]["price"], "4,350원", f"정가 4350 → 「{rows['작은 케이크']['price']}」(정답 「4,350원」)")

    # C6 판매 중인 상품이 없으면 안내 문구가 보인다
    def test_c6_empty_list_message(self):
        cake = make_category("케이크", "cake", 1)
        make_product("판매 중지 상품", cake, is_active=False)
        response = self.client.get(LIST)
        self.assertEqual(response.status_code, 200, f"판매 중 0개 → 응답 {response.status_code}(정답 200)")
        self.assertEqual(read_rows(response.content), [], "판매 중 0개인데 줄이 보인다")
        self.assertIn("판매 중인 상품이 없습니다.", response.content.decode("utf-8"), "안내 문구 「판매 중인 상품이 없습니다.」가 없다")

    # C7 상품 상세의 별점도 목록과 같게 보인다
    def test_c7_detail_rating_matches_list(self):
        cake = make_category("케이크", "cake", 1)
        rated = make_product("별점 있음", cake, reviews=[4, 4, 5, 4, (1, True)])
        unrated = make_product("별점 없음", cake)
        rows = by_name(rows_of(self.client))
        for product, expected in ((rated, "4.3 (4)"), (unrated, "리뷰 없음")):
            html = self.client.get(f"/products/{product.slug}/").content.decode("utf-8")
            found = re.search(r'리뷰 <span class="muted">([^<]*)</span>', html)
            detail = found.group(1).strip() if found else None
            self.assertEqual(rows[product.name]["rating"], expected, f"{product.name} 목록 별점 「{rows[product.name]['rating']}」(정답 「{expected}」)")
            self.assertEqual(detail, expected, f"{product.name} 상세 별점 「{detail}」(정답 「{expected}」, 목록과 같아야 한다)")
