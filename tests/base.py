"""공통 Fixture — 모든 기능 테스트가 같은 원본 데이터 위에서 돈다.

- 데이터: 저장소의 원본 데이터 파일 `bakerydemo/base/fixtures/bakerydemo.json`(지금 DB를 만든 바로 그 파일).
  판이 바뀌어도 시작이 깨지지 않도록, **지금 판에 없는 모델·필드는 건너뛰고** 불러온다(LOAD_REPORT에 기록).
- 이미지 파일: 프로세스마다 한 번 임시 폴더로 복사하고 MEDIA_ROOT를 그곳으로 돌린다(실제 media/를 건드리지 않음).
- 검색 색인: 불러온 뒤 `update_index`로 만든다.
- 테스트는 Wagtail 내부 모듈을 import하지 않는다(`django.apps.apps.get_model`만 쓴다) — 판이 바뀌어도 그대로 돈다.
"""
import atexit
import io
import json
import os
import shutil
import tempfile
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "bakerydemo" / "base" / "fixtures" / "bakerydemo.json"
FIXTURE_MEDIA = ROOT / "bakerydemo" / "base" / "fixtures" / "media"
EXPECTED = Path(__file__).resolve().parent / "expected"

# 내부 기록용이라 유저 기능과 무관하고, 판에 따라 위치가 바뀌는 모델(검색어 기록)은 불러오지 않는다.
SKIP_MODELS = {"wagtailsearch.query", "wagtailsearch.querydailyhits"}

LOAD_REPORT = {"skipped_models": set(), "dropped_fields": set()}

_MEDIA_DIR = None


def media_dir() -> str:
    """원본 이미지를 담은 임시 MEDIA_ROOT (프로세스당 한 번 복사)."""
    global _MEDIA_DIR
    if _MEDIA_DIR is None:
        _MEDIA_DIR = tempfile.mkdtemp(prefix="bakery-test-media-")
        shutil.copytree(FIXTURE_MEDIA, _MEDIA_DIR, dirs_exist_ok=True)
        atexit.register(shutil.rmtree, _MEDIA_DIR, ignore_errors=True)
    return _MEDIA_DIR


def expected(name: str):
    """tests/expected/<name>.json — 원본 사이트가 실제로 낸 값(기대값)."""
    with open(EXPECTED / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


# 예전 판 데이터 형식 → 새 판 형식. Wagtail 자체 migration이 실제 DB에 하는 것과 같은 변환이다.
# (wagtailcore 0086: permission_type 문자열 → auth.Permission 외래키)
_PERMISSION_CODENAME = {
    "add": "add_page", "edit": "change_page", "publish": "publish_page",
    "lock": "lock_page", "unlock": "unlock_page", "bulk_delete": "bulk_delete_page",
}


def _upgrade_fields(label, model, fields):
    if label == "wagtailcore.grouppagepermission" and "permission_type" in fields \
            and "permission" in {f.name for f in model._meta.get_fields()}:
        code = _PERMISSION_CODENAME[fields.pop("permission_type")]
        fields["permission"] = [code, "wagtailcore", "page"]
        LOAD_REPORT["dropped_fields"].add(f"{label}.permission_type→permission")
    # wagtailcore 0054 이후 Page.locale 필수 — 원본 데이터에는 없으니 기본 언어로 채운다
    if label == "wagtailcore.page" and "locale" not in fields \
            and "locale" in {f.name for f in model._meta.get_fields()}:
        Locale = apps.get_model("wagtailcore", "Locale")
        fields["locale"] = Locale.get_default().pk if hasattr(Locale, "get_default") \
            else Locale.objects.first().pk
    return fields


def _compatible_fixture_path() -> str:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    keep = []
    for obj in data:
        label = obj["model"].lower()
        if label in SKIP_MODELS:
            LOAD_REPORT["skipped_models"].add(label)
            continue
        try:
            model = apps.get_model(label)
        except LookupError:
            LOAD_REPORT["skipped_models"].add(label)
            continue
        names = set()
        for f in model._meta.get_fields():
            names.add(f.name)
            if getattr(f, "attname", None):
                names.add(f.attname)
        src = _upgrade_fields(label, model, dict(obj["fields"]))
        fields = {}
        for k, v in src.items():
            if k in names:
                fields[k] = v
            else:
                LOAD_REPORT["dropped_fields"].add(f"{label}.{k}")
        keep.append({**obj, "fields": fields})
    fd, path = tempfile.mkstemp(prefix="bakery-fixture-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(keep, f)
    atexit.register(lambda p=path: os.path.exists(p) and os.remove(p))
    return path


def load_bakery_data():
    """load_initial_data 명령과 같은 순서로 원본 데이터를 넣는다(파일 복사는 media_dir()이 대신)."""
    Site = apps.get_model("wagtailcore", "Site")
    Page = apps.get_model("wagtailcore", "Page")
    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", _compatible_fixture_path(), verbosity=0)
    call_command("update_index", verbosity=0, stdout=io.StringIO())


@override_settings(MEDIA_ROOT=media_dir())
class BakeryTestCase(TestCase):
    """원본 데이터(페이지 31 · 이미지 37)가 들어 있는 상태에서 시작한다."""

    @classmethod
    def setUpTestData(cls):
        load_bakery_data()

    # 작은 도우미 — 검증 로직의 중복을 줄인다
    def get_ok(self, url):
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200, f"{url} → {r.status_code}")
        return r

    def text(self, response) -> str:
        return response.content.decode("utf-8")

    def get_json(self, url, status=200):
        r = self.client.get(url)
        self.assertEqual(r.status_code, status, f"{url} → {r.status_code}")
        return r.json()
