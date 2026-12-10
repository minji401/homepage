from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import Profile
from cms.models import Application
from cms.pii import encrypt_text
from cms.site_menu import SITE_MENU


class SubPageTests(TestCase):
    databases = {"default", "shared"}

    def test_every_menu_page_opens_and_marks_itself(self):
        for section in SITE_MENU:
            for page in section["pages"]:
                with self.subTest(page["url"]):
                    response = self.client.get(page["url"])
                    self.assertContains(response, 'class="hm-header"')
                    self.assertContains(response, f'<a href="{page["url"]}" aria-current="page">{page["name"]}</a>')

    def test_child_page_marks_parent_menu(self):
        response = self.client.get("/service/home_bath.html")
        self.assertContains(response, '<a href="/service/home_visit.html" aria-current="page">')


class StaffHomeTests(TestCase):
    databases = {"default", "shared"}

    def setUp(self):
        user = User.objects.create_user("boss@example.com", password="GoodPass1!", is_staff=True)
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.name = "관리자"
        profile.role = Profile.ROLE_ADMIN
        profile.status = Profile.STATUS_ACTIVE
        profile.phone = "01000000000"
        profile.save()
        self.client.force_login(user)

    def _apply(self, status):
        Application.objects.create(
            kind="tour", status=status, name=encrypt_text("홍길동"), phone=encrypt_text("01012345678")
        )

    def test_new_application_counts_as_waiting(self):
        for status in ("received", "waiting", "done"):
            self._apply(status)
        response = self.client.get("/staff/")
        self.assertContains(response, "답을 기다리는 신청이 2건 있어요.")
        self.assertContains(response, "홍길동", count=2)

    def test_write_forms_open(self):
        for slug in ("notice", "gallery", "menu", "faq"):
            with self.subTest(slug):
                self.assertContains(self.client.get(f"/staff/posts/{slug}/new/"), 'class="write-form"')
