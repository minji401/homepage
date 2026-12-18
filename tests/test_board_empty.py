from django.core.cache import cache
from django.test import TestCase

from cms.models import Post


class EmptyBoardTests(TestCase):
    def setUp(self):
        Post.objects.all().delete()
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_empty_notice_board_shows_no_sample_posts(self):
        response = self.client.get("/community/notice.html", secure=True)
        self.assertContains(response, "아직 등록된 공지사항이 없습니다.")
        self.assertNotContains(response, "시설 점검 안내")

    def test_empty_menu_board_shows_no_sample_posts(self):
        response = self.client.get("/community/menu.html", secure=True)
        self.assertContains(response, "아직 등록된 식단표가 없습니다.")
        self.assertNotContains(response, "9월 14일 ~ 9월 20일")
