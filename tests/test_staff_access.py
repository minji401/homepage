from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import Profile


class StaffAccessTests(TestCase):
    def test_anonymous_staff_pages_redirect_to_login(self):
        for path in ("/staff/", "/staff/applications/", "/staff/calendar/", "/staff/calendar/data/"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 302, path)
            self.assertIn("/login.html", response.url)

    def test_member_cannot_open_staff_or_calendar(self):
        user = User.objects.create_user("member@example.com", password="GoodPass1!")
        profile = user.profile
        profile.name = "홍길동"
        profile.phone = "01012345678"
        profile.role = Profile.ROLE_MEMBER
        profile.status = Profile.STATUS_ACTIVE
        profile.save()
        self.client.force_login(user)
        for path in ("/staff/", "/staff/calendar/", "/staff/calendar/data/"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 403, path)

    def test_admin_can_open_staff_dashboard(self):
        user = User.objects.create_user("admin@example.com", password="GoodPass1!", is_staff=True)
        profile = user.profile
        profile.name = "관리자"
        profile.phone = "01011112222"
        profile.role = Profile.ROLE_ADMIN
        profile.status = Profile.STATUS_ACTIVE
        profile.save()
        self.client.force_login(user)
        response = self.client.get("/staff/")
        self.assertEqual(response.status_code, 200)
