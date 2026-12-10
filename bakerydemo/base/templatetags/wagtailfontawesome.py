"""{% load wagtailfontawesome %}{% fontawesome_css %} — wagtailfontawesome 1.1.4(MIT)의 템플릿 태그를 그대로 옮김.

패키지가 Wagtail 8.1에서 불러와지지 않아(wagtail.core · pkg_resources) 공개 화면에 쓰던 태그만 앱 안에 둔다.
템플릿(templates/includes/head.html)과 화면 HTML 출력은 원본과 같다. 정적 파일: static/wagtailfontawesome/.
"""
from django import template
from django.conf import settings
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """
    Return the URL to the Font Awesome CSS.
    (Django 6의 format_html은 인자 없는 호출을 막아서, 같은 출력을 인자 방식으로 만든다)
    """
    return format_html(
        '<link rel="stylesheet" href="{}wagtailfontawesome/css/fontawesome.css">',
        settings.STATIC_URL,
    )
