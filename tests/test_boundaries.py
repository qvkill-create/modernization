"""S3 · 시각 경계(F-LOC-003/004)와 S4 · 메일 발송(F-CONTACT-004).

시스템 경계만 모킹한다: 시각은 bakerydemo.locations.models 안의 datetime.now, 메일은 Django 테스트 메일함.
"""
import datetime as dt
from unittest import mock

from django.core import mail

from .base import BakeryTestCase, expected
from .html_text import location_status

SCREENS = expected("screens")
OPEN = SCREENS["status_sentences"]["open"]
CLOSED = SCREENS["status_sentences"]["closed"]


class _FixedNow(dt.datetime):
    fixed = None

    @classmethod
    def now(cls, tz=None):
        return cls.fixed


class OpeningStatusTests(BakeryTestCase):
    """Reykjavik 영업시간(원본 데이터): MON 09-18 · TUES 09-20 · WED 06-18 · THUR 09-22 · FRI 09-18 · SAT 09-13 · SUN 휴무."""

    URL = "/locations/reykjavik/"

    # (설명, 고정 시각, 기대 문장) — 2026-12-07이 월요일
    CASES = [
        ("T-LOC-004-FUNC-001 월 여는 시각 정각(포함)", dt.datetime(2026, 12, 7, 9, 0, 0), OPEN),
        ("T-LOC-004-FUNC-002 월 여는 시각 1초 전", dt.datetime(2026, 12, 7, 8, 59, 59), CLOSED),
        ("T-LOC-004-FUNC-003 월 닫는 시각 정각(포함)", dt.datetime(2026, 12, 7, 18, 0, 0), OPEN),
        ("T-LOC-004-FUNC-004 월 닫는 시각 1초 후", dt.datetime(2026, 12, 7, 18, 0, 1), CLOSED),
        ("T-LOC-004-FUNC-005 수 이른 개점 06:00", dt.datetime(2026, 12, 9, 6, 0, 0), OPEN),
        ("T-LOC-004-FUNC-006 토 영업 중", dt.datetime(2026, 12, 12, 12, 0, 0), OPEN),
        ("T-LOC-004-FUNC-007 일 휴무(시간 없음)", dt.datetime(2026, 12, 13, 12, 0, 0), CLOSED),
        # B-7 원본 버그 고정: DB 요일 코드 TUES·THUR ≠ strftime('%a').upper()의 TUE·THU → 화·목은 영업시간이어도 closed
        ("T-LOC-004-REG-001 화 영업시간 안이지만 closed(B-7)", dt.datetime(2026, 12, 8, 12, 0, 0), CLOSED),
        ("T-LOC-004-REG-002 목 영업시간 안이지만 closed(B-7)", dt.datetime(2026, 12, 10, 12, 0, 0), CLOSED),
    ]

    def test_T_LOC_003_FUNC_001_status_sentence_by_time(self):
        """F-LOC-003 · F-LOC-004 · Given 시각 고정 / When 매장 화면 GET / Then 영업 상태 문장이 원본 규칙대로"""
        for label, when, sentence in self.CASES:
            with self.subTest(case=label):
                _FixedNow.fixed = when
                with mock.patch("bakerydemo.locations.models.datetime", _FixedNow):
                    html = self.text(self.get_ok(self.URL))
                self.assertEqual(location_status(html), sentence)


class ContactMailTests(BakeryTestCase):
    C = SCREENS["contact"]

    def test_T_CONTACT_004_FUNC_001_valid_submit_sends_mail(self):
        """F-CONTACT-004 · When 바른 문의 POST / Then 메일 1통이 us@example.com으로, 원본 제목으로, 보낸 내용을 담아 간다"""
        r = self.client.post("/contact-us/", {
            "subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com",
            "purpose": "Question", "body": "Is the rye bread vegan?"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertEqual(msg.to, self.C["mail_to"])
        self.assertEqual(msg.subject, self.C["mail_subject"])
        self.assertIn("Is the rye bread vegan?", msg.body)

    def test_T_CONTACT_004_FUNC_002_invalid_submit_sends_nothing(self):
        """F-CONTACT-004 · When 잘못된 문의 POST / Then 메일이 가지 않는다"""
        self.client.post("/contact-us/", {"subject": "", "your_name": "", "your_email": "bad"})
        self.assertEqual(len(mail.outbox), 0)
