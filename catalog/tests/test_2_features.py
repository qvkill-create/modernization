"""문제 2 회원가 — 회귀 테스트(지킬 기능). 고치기 전과 후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-2.md)으로 계산한 값이다. 지금 화면 값을 베끼지 않는다.
데이터는 notes/keep-2.md 「정답 데이터셋」(입력 → 정답)대로 작게 만든다.
지금 틀린 장바구니 단가(C1)는 여기서 확인하지 않는다 — 재현 테스트(test_2_problem.py)가 맡는다.
"""

import re

from django.test import TestCase

from catalog.models import Category
from catalog.tests.factories import make_product
from catalog.tests.pricing_flow import screen_prices, set_tier

WALNUT = "walnut-campagne"


def make_priced(name, price, slug):
    category = Category.objects.get_or_create(slug="bread", defaults={"name": "빵", "display_order": 1})[0]
    return make_product(name, category, price=price, slug=slug)


def order_total_of(client, items):
    """골드로 (slug, 수량) 목록을 장바구니에 담아 주문하고, 주문 완료 화면의 금액 줄을 돌려준다."""
    set_tier(client, "gold")
    client.post("/cart/clear/")
    for slug, quantity in items:
        client.post(f"/cart/add/{slug}/", {"quantity": quantity})
    html = client.post("/order/", follow=True).content.decode("utf-8")
    rows = re.findall(r'<tr data-line="([\w-]+)".*?data-col="line_total"[^>]*>(.*?)</td>', html, flags=re.S)
    total = re.search(r'id="order-total"[^>]*>(.*?)</', html, flags=re.S).group(1).strip()
    return {slug: " ".join(text.split()) for slug, text in rows}, total


class MemberPriceFeatureTests(TestCase):
    # ---------- P1 ----------
    # P1 일반 등급에는 모든 화면에서 정가가 보인다
    def test_p1_basic_tier_sees_list_price_in_list_and_detail(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        seen = screen_prices(self.client, WALNUT, quantity=1, tier="basic")
        self.assertEqual(seen["list"], "4,350원", f"일반 등급 목록 → 「{seen['list']}」(정답 「4,350원」)")
        self.assertEqual(seen["detail"], "4,350원", f"일반 등급 상세 → 「{seen['detail']}」(정답 「4,350원」)")

    # P1 일반 등급에는 모든 화면에서 정가가 보인다
    def test_p1_gold_tier_sees_discounted_price_for_same_product(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        seen = screen_prices(self.client, WALNUT, quantity=1, tier="gold")
        self.assertEqual(seen["list"], "3,910원", f"골드 목록 → 「{seen['list']}」(정답 「3,910원」)")

    # P1 일반 등급에는 모든 화면에서 정가가 보인다
    def test_p1_basic_tier_cart_and_order_use_list_price_without_banner(self):
        make_priced("통밀 식빵", 2995, "whole-bread")
        seen = screen_prices(self.client, "whole-bread", quantity=3, tier="basic")
        self.assertEqual(seen["cart_unit"], "2,995원", f"일반 장바구니 단가 → 「{seen['cart_unit']}」(정답 「2,995원」)")
        self.assertEqual(seen["cart_line"], "8,985원", f"일반 장바구니 줄 금액 → 「{seen['cart_line']}」(정답 「8,985원」)")
        self.assertEqual(seen["order_unit"], "2,995원", f"일반 주문 단가 → 「{seen['order_unit']}」(정답 「2,995원」)")
        self.assertEqual(seen["order_total"], "8,985원", f"일반 주문 금액 → 「{seen['order_total']}」(정답 「8,985원」)")
        self.assertEqual(seen["banner"], "", f"일반 등급 배너 → 「{seen['banner']}」(정답: 배너 없음)")

    # ---------- P2 ----------
    # P2 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다
    def test_p2_gold_price_drops_remainder_under_ten_won(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        seen = screen_prices(self.client, WALNUT, quantity=1, tier="gold")
        for screen in ("list", "detail", "order_unit"):
            self.assertEqual(seen[screen], "3,910원", f"정가 4,350원 골드 {screen} → 「{seen[screen]}」(정답 「3,910원」: 3,915에서 끝자리 버림)")

    # P2 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다
    def test_p2_gold_price_when_no_remainder_to_drop(self):
        make_priced("단순 롤", 5000, "plain-roll")
        seen = screen_prices(self.client, "plain-roll", quantity=1, tier="gold")
        for screen in ("list", "detail", "order_unit"):
            self.assertEqual(seen[screen], "4,500원", f"정가 5,000원 골드 {screen} → 「{seen[screen]}」(정답 「4,500원」)")

    # ---------- P3 ----------
    # P3 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다
    def test_p3_order_line_is_unit_times_quantity(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        seen = screen_prices(self.client, WALNUT, quantity=2, tier="gold")
        self.assertEqual(seen["order_total"], "7,820원", f"골드 3,910원 2개 주문 금액 → 「{seen['order_total']}」(정답 「7,820원」)")

    # P3 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다
    def test_p3_order_total_is_sum_of_lines(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        make_priced("단순 롤", 5000, "plain-roll")
        lines, total = order_total_of(self.client, [(WALNUT, 2), ("plain-roll", 1)])
        self.assertEqual(lines[WALNUT], "7,820원", f"3,910원 2개 줄 금액 → 「{lines[WALNUT]}」(정답 「7,820원」)")
        self.assertEqual(lines["plain-roll"], "4,500원", f"4,500원 1개 줄 금액 → 「{lines['plain-roll']}」(정답 「4,500원」)")
        self.assertEqual(total, "12,320원", f"주문 금액 → 「{total}」(정답 「12,320원」 = 7,820 + 4,500)")

    # ---------- P4 ----------
    # P4 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다
    def test_p4_banner_shows_current_discount_rate(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        seen = screen_prices(self.client, WALNUT, quantity=1, tier="gold")
        self.assertEqual(seen["banner"], "골드 회원 10% 할인", f"할인율 10% 골드 배너 → 「{seen['banner']}」(정답 「골드 회원 10% 할인」)")
