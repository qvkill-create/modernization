"""S1 · 공개 화면 HTTP 응답 — F-MENU · F-BLOG · F-BREAD · F-LOC-001/002/005 · F-SEARCH · F-CONTACT-001~003.

기대값: tests/expected/screens.json (notes/before/ 원본 화면에서 tests/html_text.py 규칙으로 뽑음).
화면 하나하나를 따로 쓰지 않고, 「주소 → 보이는 글자」 표를 파라미터로 돌린다(subTest).
"""
from bakerydemo.breads.models import BreadPage, BreadsIndexPage

from .base import BakeryTestCase, expected
from .html_text import main_html, main_text

E = expected("screens")
SCREENS = E["screens"]

# 화면 주소 → 기능 ID (기능–테스트 매핑, harness/MAP.md와 같은 내용)
FEATURE_OF = {
    "/": "F-MENU-001", "/gallery/": "F-MENU-004", "/about/": "F-MENU-004", "/nonexistent/": "F-MENU-005",
    "/blog/": "F-BLOG-001,F-BLOG-002", "/breads/": "F-BREAD-001", "/locations/": "F-LOC-001",
    "/contact-us/": "F-CONTACT-001",
}


def feature_of(url):
    if url in FEATURE_OF:
        return FEATURE_OF[url]
    if url.startswith("/blog/tags/"):
        return "F-BLOG-003"
    if url.startswith("/blog/"):
        return "F-BLOG-005"
    if url.startswith("/breads/"):
        return "F-BREAD-002"
    if url.startswith("/locations/"):
        return "F-LOC-002,F-LOC-005"
    if url.startswith("/search/"):
        return "F-SEARCH-001~005"
    return "?"


class ScreenTextTests(BakeryTestCase):
    def test_T_REG_ALL_screens_main_text_equals_original(self):
        """T-MENU-001-REG-001 외 44개 화면 · Given 원본 데이터 / When 각 주소 GET / Then 상태 코드와 <main>의 보이는 글자가 원본과 같다
        (본문 StreamField · 블로그 날짜 형식 · 영업시간 표시 · 검색 결과와 순서 · 태그별 글과 순서(B-1)를 한꺼번에 지킨다)"""
        self.assertEqual(len(SCREENS), 44)
        for url, exp in SCREENS.items():
            with self.subTest(url=url, feature=feature_of(url)):
                r = self.client.get(url)
                self.assertEqual(r.status_code, exp["status"])
                if exp["status"] == 404:
                    # 원본은 개발 설정(DEBUG=True)의 디버그 404 화면이라 글자를 비교할 수 없다(테스트는 항상 DEBUG=False).
                    continue
                self.assertEqual(main_text(r.content.decode("utf-8")), exp["main_text"])


class MenuTests(BakeryTestCase):
    def test_T_MENU_002_FUNC_001_top_menu_items(self):
        """F-MENU-002 · When 홈 GET / Then 상단 메뉴가 원본과 같은 6개 항목·순서이고 모두 200"""
        html = self.text(self.get_ok("/"))
        import re
        nav = re.search(r'<nav[^>]*id="main-navigation".*?</nav>', html, re.S).group(0)
        items = [list(x) for x in re.findall(r'<a href="([^"]+)"[^>]*role="menuitem"[^>]*>\s*([^<]*?)\s*<', nav)]
        self.assertEqual(items, E["menu"])
        for href, _ in items:
            with self.subTest(href=href):
                self.get_ok(href)

    def test_T_MENU_003_FUNC_001_mobile_toggle_markup(self):
        """F-MENU-003 · Then ☰ 단추의 속성과 jQuery·bootstrap 스크립트가 있다(열림 자체는 브라우저 수동 확인 C-9)"""
        html = self.text(self.get_ok("/"))
        for attr in E["menu_toggle"]["button_attrs"]:
            self.assertIn(attr, html)
        for js in E["menu_toggle"]["scripts"]:
            self.assertIn(js, html)

    def test_T_MENU_006_FUNC_001_search_box_on_every_screen(self):
        """F-MENU-006 · Then 어느 화면에나 GET /search 로 q를 보내는 검색 상자가 있다"""
        for url in ("/", "/blog/", "/breads/", "/locations/", "/contact-us/"):
            with self.subTest(url=url):
                html = self.text(self.get_ok(url))
                self.assertIn('<form action="/search" method="get"', html)
                self.assertIn('name="q"', html)


class BlogTagTests(BakeryTestCase):
    def test_T_BLOG_004_FUNC_001_unknown_tag_redirects_with_message(self):
        """F-BLOG-004 · When 없는 태그 GET / Then 302 → /blog/, 따라가면 안내 문구가 보인다"""
        t = E["tag_not_found"]
        r = self.client.get(t["url"])
        self.assertEqual(r.status_code, t["status"])
        self.assertEqual(r["Location"], t["location"])
        page = self.client.get(t["url"], follow=True)
        from html import unescape
        self.assertIn(t["message"], unescape(self.text(page)))


class BreadPagingTests(BakeryTestCase):
    """F-BREAD-004 · 쪽 크기 12의 경계 — 원본 11개에 작은 데이터를 더해 12 · 13개를 만든다(Factory)."""

    def add_breads(self, n):
        index = BreadsIndexPage.objects.get()
        start = BreadPage.objects.count()
        for i in range(start, start + n):
            index.add_child(instance=BreadPage(title=f"Test bread {i}", slug=f"test-bread-{i}"))

    def bread_links(self, url):
        import re
        html = main_html(self.text(self.get_ok(url)))
        return re.findall(r'href="(/breads/[^"/]+/)"', html)

    def test_T_BREAD_004_FUNC_001_page_size_boundary(self):
        """Given 빵 12개 / Then 1쪽에 12개 · Given 13개 / Then 1쪽 12개, 2쪽 1개"""
        for total, page1, page2 in ((12, 12, None), (13, 12, 1)):
            with self.subTest(total=total):
                current = BreadPage.objects.count()
                self.add_breads(total - current)
                self.assertEqual(len(set(self.bread_links("/breads/"))), page1)
                if page2 is not None:
                    self.assertEqual(len(set(self.bread_links("/breads/?page=2"))), page2)

    def test_T_BREAD_004_FUNC_002_bad_page_numbers(self):
        """Given 13개 / When ?page=abc / Then 1쪽 · When ?page=99 / Then 마지막 쪽(2쪽)"""
        self.add_breads(2)
        self.assertEqual(self.bread_links("/breads/?page=abc"), self.bread_links("/breads/"))
        self.assertEqual(self.bread_links("/breads/?page=99"), self.bread_links("/breads/?page=2"))


class ContactFormTests(BakeryTestCase):
    C = E["contact"]
    VALID = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com",
             "purpose": "Comment", "body": "Nice bread"}

    def test_T_CONTACT_001_FUNC_001_form_fields(self):
        """F-CONTACT-001 · Then 입력칸 5개 이름과 purpose 선택지가 원본과 같다"""
        html = self.text(self.get_ok("/contact-us/"))
        for name in self.C["fields"]:
            self.assertIn(f'name="{name}"', html)
        for choice in self.C["purpose_choices"]:
            self.assertIn(f'<option value="{choice}">{choice}</option>', html)

    def test_T_CONTACT_002_FUNC_001_valid_submit_shows_thanks(self):
        """F-CONTACT-002 · When 모든 칸을 바르게 POST / Then 감사 화면의 글자가 원본과 같다"""
        r = self.client.post("/contact-us/", self.VALID)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(main_text(self.text(r)), self.C["thanks_main_text"])

    def test_T_CONTACT_003_FUNC_001_invalid_submits_redisplay_form(self):
        """F-CONTACT-003 · When 빈 칸 · 잘못된 이메일 · 목록 밖 purpose / Then 200으로 입력 화면이 다시 뜨고 감사 화면이 아니다"""
        cases = {
            "빈 칸": {**self.VALID, "subject": "", "body": ""},
            "잘못된 이메일": {**self.VALID, "your_email": "not-an-email"},
            "목록 밖 purpose": {**self.VALID, "purpose": "Other"},
        }
        for label, data in cases.items():
            with self.subTest(case=label):
                r = self.client.post("/contact-us/", data)
                self.assertEqual(r.status_code, 200)
                html = self.text(r)
                self.assertNotIn("Thanks!", html)
                self.assertIn('name="subject"', html)
