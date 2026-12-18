from django.test import SimpleTestCase

from cms.richtext import headline_from_text, headline_to_text, render_rich, rich_plain, sanitize_rich


class RichTextTests(SimpleTestCase):
    def test_keeps_allowed_formatting(self):
        html = '<p class="rt-align-center"><strong>굵게</strong> <span class="rt-size-l rt-color-red">크게</span></p><ul><li>하나</li></ul>'
        self.assertEqual(sanitize_rich(html), html)

    def test_strips_scripts_attributes_and_unknown_classes(self):
        dirty = '<p onclick="x()" style="color:red" class="rt-size-l evil">안녕<script>alert(1)</script><img src=x onerror=alert(1)><a href="javascript:x">링크</a></p>'
        self.assertEqual(sanitize_rich(dirty), '<p class="rt-size-l">안녕링크</p>')

    def test_closes_unbalanced_tags(self):
        self.assertEqual(sanitize_rich("<p><b>굵게</p>"), "<p><b>굵게</b></p>")

    def test_plain_text_keeps_line_breaks_and_escapes(self):
        self.assertEqual(str(render_rich("첫 줄\n<둘째 줄>")), "첫 줄<br>&lt;둘째 줄&gt;")

    def test_rich_plain_for_search(self):
        self.assertEqual(rich_plain("<p>가&amp;나</p><p>다</p>"), "가&나 다")

    def test_headline_round_trip(self):
        stored = headline_from_text("따스한 손길로 전하는 사랑,\r\n헤리움 케어센터가 함께합니다.")
        self.assertEqual(stored, "따스한 손길로 전하는 사랑,<br>헤리움 케어센터가 함께합니다.")
        self.assertEqual(headline_to_text("<span>따스한 손길</span>로,<br><span>헤리움</span>"), "따스한 손길로,\n헤리움")
