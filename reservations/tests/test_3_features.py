"""문제 3 픽업 예약 — 회귀 테스트(지킬 기능). 고치기 전과 후 모두 통과해야 한다.

맞다고 볼 값은 업무 규칙(docs/rules-3.md)으로 정한 결과다. 지금 화면 값을 베끼지 않는다.
데이터는 notes/keep-3.md 「정답 데이터셋」(입력 → 정답)대로 작게 만든다. 지금 시각은 2026-12-01(화) 14:00으로 고정한다.
휴무 요일 판단(C1)이 걸려 있어서 픽업 날짜는 화~토요일만 쓴다.
"""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"  # 화요일
SLUG = "walnut-campagne"
MSG_HOURS = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_LEAD = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."
MSG_DAYS = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_QTY = "한 번에 1~10개까지 예약할 수 있습니다."


class PickupFeatureTests(TestCase):
    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        self.product = make_product("호두 깜빠뉴", make_category("빵", "bread", 1), price=4350, slug=SLUG)

    def go(self, quantity, date, time):
        with frozen_now(NOW):
            return reserve(self.client, self.store, SLUG, quantity, date, time)

    def assertAccepted(self, result, label):
        self.assertTrue(result["ok"], f"{label} → 「{result['message']}」(정답 「예약 완료」)")

    def assertRejected(self, result, expected, label):
        self.assertEqual(result["message"], expected, f"{label} → 「{result['message']}」(정답 「{expected}」)")
        self.assertFalse(result["ok"], f"{label} → 거절돼야 하는데 접수됐다")

    # ---------- OK ----------
    # OK 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다
    def test_ok_valid_reservation_saved_with_notification(self):
        result = self.go(2, "2026-12-02", "11:00")
        self.assertAccepted(result, "수요일 11:00 2개")
        self.assertEqual(saved_counts(), {"reservations": 1, "notifications": 1}, f"저장 {saved_counts()}(정답: 예약 1건 · 알림 1건)")

    # OK 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다
    def test_ok_rejected_reservation_saves_nothing(self):
        self.go(2, "2026-12-02", "19:31")
        self.assertEqual(saved_counts(), {"reservations": 0, "notifications": 0}, f"거절 뒤 저장 {saved_counts()}(정답: 0건 · 0건)")

    # ---------- RP2 ----------
    # RP2 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다
    def test_rp2_last_pickup_1930_accepted_1931_rejected(self):
        self.assertAccepted(self.go(2, "2026-12-02", "19:30"), "19:30")
        self.assertRejected(self.go(2, "2026-12-03", "19:31"), MSG_HOURS, "19:31")

    # RP2 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다
    def test_rp2_opening_0800_accepted_0759_rejected(self):
        self.assertAccepted(self.go(2, "2026-12-02", "08:00"), "08:00")
        self.assertRejected(self.go(2, "2026-12-03", "07:59"), MSG_HOURS, "07:59")

    # ---------- RP3 ----------
    # RP3 픽업은 지금부터 2시간 뒤부터 받는다
    def test_rp3_exactly_two_hours_later_accepted_one_minute_earlier_rejected(self):
        self.assertAccepted(self.go(2, "2026-12-01", "16:00"), "지금 14:00, 16:00")
        self.assertRejected(self.go(2, "2026-12-01", "15:59"), MSG_LEAD, "지금 14:00, 15:59")

    # ---------- RP4 ----------
    # RP4 픽업 날짜는 오늘부터 7일 이내만 받는다
    def test_rp4_seventh_day_accepted_eighth_day_rejected(self):
        self.assertAccepted(self.go(2, "2026-12-08", "11:00"), "7일째(12-08)")
        self.assertRejected(self.go(2, "2026-12-09", "11:00"), MSG_DAYS, "8일째(12-09)")

    # ---------- RP5 ----------
    # RP5 한 번에 1~10개만 받는다
    def test_rp5_one_and_ten_accepted(self):
        self.assertAccepted(self.go(1, "2026-12-02", "11:00"), "1개")
        self.assertAccepted(self.go(10, "2026-12-03", "11:00"), "10개")

    # RP5 한 번에 1~10개만 받는다
    def test_rp5_zero_and_eleven_rejected(self):
        self.assertRejected(self.go(0, "2026-12-02", "11:00"), MSG_QTY, "0개")
        self.assertRejected(self.go(11, "2026-12-02", "11:00"), MSG_QTY, "11개")

    # ---------- RP6 ----------
    # RP6 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내한다
    def test_rp6_same_time_filling_limit_exactly_accepted(self):
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        self.assertAccepted(self.go(10, "2026-12-02", "11:00"), "11:00에 10개")
        self.assertAccepted(self.go(2, "2026-12-02", "11:00"), "같은 11:00에 2개(10 + 2 = 12)")

    # RP6 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내한다
    def test_rp6_same_time_over_limit_rejected_with_remaining(self):
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)
        self.assertAccepted(self.go(10, "2026-12-02", "11:00"), "11:00에 10개")
        self.assertRejected(
            self.go(3, "2026-12-02", "11:00"),
            "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개).",
            "같은 11:00에 3개(10 + 3 > 12)",
        )

    # ---------- PRIO ----------
    # PRIO 여러 규칙을 함께 어겨도 안내는 우선순위가 가장 높은 하나만 보인다
    def test_prio_quantity_message_wins_over_date_and_time(self):
        self.assertRejected(self.go(11, "2026-12-09", "07:59"), MSG_QTY, "수량 11개 + 8일째 + 07:59")

    # PRIO 여러 규칙을 함께 어겨도 안내는 우선순위가 가장 높은 하나만 보인다
    def test_prio_date_message_wins_over_time(self):
        self.assertRejected(self.go(2, "2026-12-09", "07:59"), MSG_DAYS, "8일째 + 07:59")
