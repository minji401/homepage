from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase

from cms.models import SiteContent, ensure_site_info


class MainHeroTextTests(TestCase):
    def setUp(self):
        cache.clear()
        ensure_site_info()

    def tearDown(self):
        cache.clear()

    def test_main_page_uses_admin_eyebrow_and_lead(self):
        SiteContent.objects.filter(key="main_eyebrow").update(body="새 윗줄")
        SiteContent.objects.filter(key="main_lead").update(body="새 소개 문장입니다.")
        response = self.client.get("/main.html", secure=True)
        self.assertContains(response, '<p class="hm-hero-eyebrow">새 윗줄</p>', html=False)
        self.assertContains(response, '<p class="hm-hero-lead">새 소개 문장입니다.</p>', html=False)

    def test_staff_save_keeps_lines_on_one_line(self):
        admin = User.objects.create_user("boss", password="x-long-pass-123", is_staff=True, is_superuser=True)
        self.client.force_login(admin)
        data = {"section": "site_info", "main_eyebrow": "  윗줄 ", "main_lead": "첫째\r\n둘째", "main_headline": "제목"}
        self.client.post("/staff/content/", data, secure=True)
        self.assertEqual(SiteContent.objects.get(key="main_lead").body, "첫째 둘째")
        self.assertEqual(SiteContent.objects.get(key="main_eyebrow").body, "윗줄")


class HeroAdminFormTests(TestCase):
    def test_content_page_shows_three_hero_fields_once(self):
        ensure_site_info()
        admin = User.objects.create_user("boss2", password="x-long-pass-123", is_staff=True, is_superuser=True)
        self.client.force_login(admin)
        html = self.client.get("/staff/content/", secure=True).content.decode()
        self.assertEqual(html.count('name="main_eyebrow"'), 1)
        self.assertEqual(html.count('name="main_lead"'), 1)
        self.assertEqual(html.count('name="main_headline"'), 1)
        self.assertEqual(html.count("js-eyebrow-preview"), 3)
        self.assertEqual(html.count("js-lead-preview"), 3)
