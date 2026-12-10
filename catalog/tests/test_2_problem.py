"""문제 2 회원가 — 재현 테스트. 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다.

C1 장바구니 단가도 상세 화면의 회원가와 같다
G1 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다
G2 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다
"""

from django.test import TestCase, override_settings

from catalog.tests.test_2_features import WALNUT, make_priced
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import describe_follow, follow_report, source_report


class MemberPriceProblemTests(TestCase):
    # C1 장바구니 단가도 상세 화면의 회원가와 같다
    def test_c1_cart_unit_equals_detail_member_price(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        seen = screen_prices(self.client, WALNUT, quantity=2, tier="gold")
        self.assertEqual(seen["cart_unit"], seen["detail"], f"장바구니 단가 {seen['cart_unit']} · 상세 회원가 {seen['detail']}")
        self.assertEqual(seen["cart_total"], seen["order_total"], f"장바구니 합계 {seen['cart_total']} · 주문 금액 {seen['order_total']}")

    # G1 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다
    def test_g1_all_five_screens_follow_setting(self):
        make_priced("호두 깜빠뉴", 4350, WALNUT)
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):
            report = follow_report(screen_prices(self.client, WALNUT, quantity=2, tier="gold"))
        following = sum(ok for ok, _ in report.values())
        self.assertEqual(following, len(report), describe_follow(report))

    # G2 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다
    def test_g2_setting_read_once_and_no_hardcoded_rate(self):
        found = source_report()
        self.assertEqual(
            (len(found["setting_reads"]), len(found["literals"])), (1, 0),
            f"설정 참조 {len(found['setting_reads'])}곳 · 하드코딩 {len(found['literals'])}곳(정답: 설정 참조 1곳 · 하드코딩 0곳)",
        )
