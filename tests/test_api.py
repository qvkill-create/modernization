"""S2 · 외부 연동 API — 기능 F-API-001~005, F-DATA-001~002(개수는 공개 API로 확인).

기대값: tests/expected/api.json (notes/before/api/ 원본 응답에서 그대로 뽑음).
"""
from .base import BakeryTestCase, expected

E = expected("api")


def rows(items):
    return [[i["id"], i["meta"]["type"], i["meta"]["slug"], i["title"]] for i in items]


class PagesApiTests(BakeryTestCase):
    def test_T_API_001_FUNC_001_pages_first_page_order_and_total(self):
        """F-API-001 · Given 원본 데이터 / When GET /api/v2/pages/ / Then 총 30건, 첫 쪽 20건이 원본과 같은 순서·값"""
        data = self.get_json("/api/v2/pages/")
        self.assertEqual(data["meta"]["total_count"], E["pages_total_count"])
        self.assertEqual(rows(data["items"]), E["pages_page1"])

    def test_T_API_001_FUNC_002_pages_second_page(self):
        """F-API-001 · When GET ?limit=20&offset=20 / Then 나머지 10건이 원본과 같은 순서·값"""
        data = self.get_json("/api/v2/pages/?limit=20&offset=20")
        self.assertEqual(rows(data["items"]), E["pages_page2"])

    def test_T_API_001_FUNC_003_pages_item_field_names(self):
        """F-API-001 · Then 항목 키(id·meta·title)와 meta 키 이름이 원본과 같다"""
        item = self.get_json("/api/v2/pages/")["items"][0]
        self.assertEqual(sorted(item.keys()), E["pages_item_keys"])
        self.assertEqual(sorted(item["meta"].keys()), E["pages_item_meta_keys"])

    def test_T_API_002_FUNC_001_pages_first_item_values(self):
        """F-API-002 · Then 첫 항목(홈)의 모든 값이 원본과 같다 — detail_url · html_url은 Site 레코드(127.0.0.1:8000) 기준"""
        item = self.get_json("/api/v2/pages/")["items"][0]
        self.assertEqual(item, E["pages_first_item"])

    def test_T_API_005_FUNC_001_limit_above_max_is_rejected(self):
        """F-API-005 · When GET ?limit=50 / Then 400과 원본과 같은 오류 메시지"""
        data = self.get_json("/api/v2/pages/?limit=50", status=E["limit_over_max"]["status"])
        self.assertEqual(data, E["limit_over_max"]["body"])


class MediaApiTests(BakeryTestCase):
    def test_T_API_003_FUNC_001_images_total_and_first_page(self):
        """F-API-003 · F-DATA-002 · When GET /api/v2/images/ / Then 총 37건, 첫 쪽 id 순서와 첫 항목 값이 원본과 같다"""
        data = self.get_json("/api/v2/images/")
        self.assertEqual(data["meta"]["total_count"], E["images_total_count"])
        self.assertEqual([i["id"] for i in data["items"]], E["images_page1_ids"])
        self.assertEqual(data["items"][0], E["images_first_item"])

    def test_T_API_004_FUNC_001_documents_empty(self):
        """F-API-004 · When GET /api/v2/documents/ / Then 0건"""
        data = self.get_json("/api/v2/documents/")
        self.assertEqual(data["meta"]["total_count"], E["documents_total_count"])
        self.assertEqual(data["items"], [])
