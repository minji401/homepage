"""관리자 글쓰기 서식(굵게·크기·색·정렬·목록)을 안전하게 저장하고 보여 주는 도구.

관리자 편집기는 정해진 태그와 rt-* 클래스만 만든다. 저장할 때와 보여 줄 때 모두
여기서 허용 목록 밖의 태그·속성을 지우므로, 붙여 넣은 글이나 손으로 고친 요청에
스크립트가 섞여 있어도 화면에 실행되지 않는다.
"""

import html
import re
from html.parser import HTMLParser

from django.utils.html import escape, linebreaks
from django.utils.text import normalize_newlines
from django.utils.safestring import mark_safe

ALLOWED_TAGS = {"p", "div", "br", "strong", "b", "em", "i", "u", "s", "span", "ul", "ol", "li", "blockquote"}
VOID_TAGS = {"br"}
# 내용까지 통째로 버리는 태그
DROP_CONTENT_TAGS = {"script", "style", "iframe", "object", "embed", "template", "noscript", "svg", "math", "head", "title"}
ALLOWED_CLASS = re.compile(r"^rt-(size-(s|l|xl)|color-(brown|gold|red|blue|gray)|align-(center|right))$")
MARKUP_RE = re.compile(r"<\s*/?\s*(p|div|br|strong|b|em|i|u|s|span|ul|ol|li|blockquote)\b[^>]*>", re.I)


class _Cleaner(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.stack = []
        self.drop_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in DROP_CONTENT_TAGS:
            self.drop_depth += 1
            return
        if self.drop_depth or tag not in ALLOWED_TAGS:
            return
        classes = []
        for name, value in attrs:
            if name.lower() == "class" and value:
                classes += [c for c in value.split() if ALLOWED_CLASS.match(c)]
        attr = ' class="%s"' % " ".join(dict.fromkeys(classes)) if classes else ""
        self.out.append("<%s%s>" % (tag, attr))
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        tag = tag.lower()
        if tag in DROP_CONTENT_TAGS:
            self.drop_depth -= 1
        elif tag not in VOID_TAGS and self.stack and self.stack[-1] == tag:
            self.stack.pop()
            self.out.append("</%s>" % tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in DROP_CONTENT_TAGS:
            self.drop_depth = max(0, self.drop_depth - 1)
            return
        if self.drop_depth or tag not in self.stack:
            return
        while self.stack:
            open_tag = self.stack.pop()
            self.out.append("</%s>" % open_tag)
            if open_tag == tag:
                break

    def handle_data(self, data):
        if not self.drop_depth:
            self.out.append(escape(data))

    def result(self):
        while self.stack:
            self.out.append("</%s>" % self.stack.pop())
        return "".join(self.out)


def has_markup(value):
    return bool(MARKUP_RE.search(value or ""))


def sanitize_rich(value):
    """허용된 태그와 rt-* 클래스만 남긴 HTML. 서식이 없는 글은 그대로 둔다."""
    text = str(value or "").strip()
    if not has_markup(text):
        return text
    cleaner = _Cleaner()
    cleaner.feed(text)
    cleaner.close()
    return cleaner.result().strip()


def render_rich(value, paragraphs=False):
    """서식 글은 정리된 HTML로, 예전처럼 그냥 적은 글은 줄바꿈을 살려 보여 준다."""
    text = str(value or "")
    if has_markup(text):
        return mark_safe(sanitize_rich(text))
    if paragraphs:
        return linebreaks(text, autoescape=True)
    return mark_safe(escape(normalize_newlines(text).strip()).replace("\n", "<br>"))


def rich_plain(value):
    """검색·목록용으로 태그를 뺀 글자만."""
    text = re.sub(r"<\s*(br|/p|/div|/li)\b[^>]*>", " ", str(value or ""), flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def headline_to_text(value):
    """저장된 환영 문구(HTML)를 관리자가 고치기 쉬운 줄글로."""
    text = re.sub(r"<\s*br\s*/?\s*>\s*", "\n", str(value or ""), flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def headline_from_text(value):
    """관리자가 적은 줄글을 메인 환영 문구 HTML로. 줄바꿈만 <br>로 바꾼다."""
    text = str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if has_markup(text):
        text = headline_to_text(text)
    lines = [escape(line.strip()) for line in text.split("\n")]
    return "<br>".join(line for line in lines if line)
