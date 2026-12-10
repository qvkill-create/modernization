"""화면 HTML에서 유저에게 보이는 글자만 뽑는다(표준 라이브러리만 사용, Django · Wagtail에 기대지 않음).

기대값을 만들 때(원본 HTML)와 테스트할 때(새 응답) 같은 규칙을 쓴다. 규칙:
- <main> … </main> 안만 본다(머리 · 꼬리 · CSRF 토큰 · 이미지 주소는 비교에서 빠진다).
- 태그와 <script>·<style> 내용은 지우고, HTML 엔티티는 풀고, 공백은 한 칸으로 모은다.
- 매장 영업 상태 문장은 시각에 따라 바뀌므로 자리표시자로 바꾼다(시각 고정 테스트에서 따로 본다).
"""
import re
from html import unescape
from html.parser import HTMLParser

STATUS_SENTENCES = (
    "This location is currently open",
    "Sorry, this location is currently closed",
)
STATUS_PLACEHOLDER = "<영업 상태>"


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def main_html(html: str) -> str:
    m = re.search(r"<main\b.*?</main>", html, re.S | re.I)
    return m.group(0) if m else ""


def visible_text(html: str) -> str:
    p = _Text()
    p.feed(html)
    return re.sub(r"\s+", " ", unescape("".join(p.parts))).strip()


def main_text(html: str) -> str:
    text = visible_text(main_html(html))
    for s in STATUS_SENTENCES:
        text = text.replace(s, STATUS_PLACEHOLDER)
    return text


def location_status(html: str) -> str:
    """매장 화면의 영업 상태 문장(없으면 빈 문자열)."""
    text = visible_text(main_html(html))
    return next((s for s in STATUS_SENTENCES if s in text), "")
