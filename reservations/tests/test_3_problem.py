"""문제 3 픽업 예약 — 재현 테스트. 고치기 전에는 실패가 정상이고, 고친 뒤 통과해야 한다.

C1 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다
C2 하루 한도는 시각이 달라도 그날 합계로 센다
지금 시각은 2026-12-01(화) 14:00으로 고정한다. 본점은 월요일 휴무다.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"
SLUG = "walnut-campagne"
MSG_CLOSED = "선택한 날(월요일)은 본점 휴무일입니다."
MSG_OVER = "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."


class PickupProblemTests(TestCase):
    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        self.product = make_product("호두 깜빠뉴", make_category("빵", "bread", 1), price=4350, slug=SLUG)
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)

    def go(self, quantity, date, time):
        with frozen_now(NOW):
            return reserve(self.client, self.store, SLUG, quantity, date, time)

    # C1 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다
    def test_c1_monday_rejected_and_nothing_saved(self):
        result = self.go(2, "2026-12-07", "11:00")
        self.assertEqual(result["message"], MSG_CLOSED, f"월요일 11:00 2개 → 「{result['message']}」(정답 「{MSG_CLOSED}」)")
        self.assertEqual(saved_counts(), {"reservations": 0, "notifications": 0}, f"월요일 거절 뒤 저장 {saved_counts()}(정답: 0건 · 0건)")

    # C1 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다
    def test_c1_sunday_accepted(self):
        result = self.go(2, "2026-12-06", "11:00")
        self.assertTrue(result["ok"], f"일요일 11:00 2개 → 「{result['message']}」(정답 「예약 완료」)")

    # C2 하루 한도는 시각이 달라도 그날 합계로 센다
    def test_c2_different_time_over_limit_rejected(self):
        self.go(10, "2026-12-02", "11:00")
        result = self.go(3, "2026-12-02", "12:00")
        self.assertEqual(result["message"], MSG_OVER, f"11:00에 10개 뒤 12:00에 3개 → 「{result['message']}」(정답 「{MSG_OVER}」)")

    # C2 하루 한도는 시각이 달라도 그날 합계로 센다
    def test_c2_different_time_exactly_filling_limit_accepted(self):
        self.go(10, "2026-12-02", "11:00")
        result = self.go(2, "2026-12-02", "12:00")
        self.assertTrue(result["ok"], f"11:00에 10개 뒤 12:00에 2개(10 + 2 = 12) → 「{result['message']}」(정답 「예약 완료」)")

    # C2 하루 한도는 시각이 달라도 그날 합계로 센다
    def test_c2_other_days_reservation_not_counted(self):
        self.go(10, "2026-12-03", "11:00")
        result = self.go(10, "2026-12-02", "12:00")
        self.assertTrue(result["ok"], f"12-03에 10개 뒤 12-02에 10개 → 「{result['message']}」(정답 「예약 완료」: 다른 날은 세지 않는다)")

    # C2 하루 한도는 시각이 달라도 그날 합계로 센다
    def test_c2_day_boundary_counts_morning_and_evening_same_day(self):
        self.go(10, "2026-12-02", "08:00")  # 서울 08:00은 UTC로 전날이다
        result = self.go(3, "2026-12-02", "19:30")
        self.assertEqual(result["message"], MSG_OVER, f"08:00에 10개 뒤 19:30에 3개 → 「{result['message']}」(정답 「{MSG_OVER}」: 같은 서울 날짜)")
