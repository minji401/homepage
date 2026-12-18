from django.core.cache import cache
from django.test import TestCase

from cms.models import SiteContent, site_phone


class SitePhoneTests(TestCase):
    def setUp(self):
        cache.clear()
        SiteContent.objects.update_or_create(key="phone", defaults={"label": "대표전화", "body": "054-111-2222"})

    def tearDown(self):
        cache.clear()

    def test_site_phone_uses_admin_value(self):
        self.assertEqual(site_phone(), "054-111-2222")

    def test_donation_page_shows_admin_phone(self):
        response = self.client.get("/volunteer/application.html", secure=True)
        self.assertContains(response, "대표전화(054-111-2222)")
        self.assertNotContains(response, "054-334-9986")
