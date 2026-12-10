from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase

from accounts.models import Profile
from cms.context_processors import clear_public_cms_cache
from cms.models import SiteContent
from cms.templatetags.cms_images import sized

JPEG = b"\xff\xd8\xff\xe0" + b"0" * 64
PHOTO = "https://res.cloudinary.com/demo/image/upload/v1/herium/care/a.jpg"


class SizedFilterTests(SimpleTestCase):
    def test_cloudinary_photo_gets_smaller_url(self):
        self.assertEqual(
            sized(PHOTO, 700),
            "https://res.cloudinary.com/demo/image/upload/c_limit,w_700,q_auto,f_auto/v1/herium/care/a.jpg",
        )

    def test_other_photos_stay_as_they_are(self):
        self.assertEqual(sized("/uploads/posts/a.jpg", 700), "/uploads/posts/a.jpg")
        self.assertEqual(sized("", 700), "")


class MainPageTests(TestCase):
    def setUp(self):
        clear_public_cms_cache()
        self.addCleanup(clear_public_cms_cache)

    def test_main_page_and_stylesheet_open(self):
        response = self.client.get("/main.html")
        self.assertContains(response, "헤리움의 돌봄")
        self.assertContains(response, "tel:054-334-9986")
        self.assertEqual(self.client.get("/home.css").status_code, 200)

    def test_care_photo_is_shown_on_main(self):
        SiteContent.objects.create(key="care_photo_nursing", label="요양원", body=PHOTO)
        self.assertContains(self.client.get("/main.html"), "w_700,q_auto,f_auto/v1/herium/care/a.jpg")


class CarePhotoStaffTests(TestCase):
    def setUp(self):
        clear_public_cms_cache()
        self.addCleanup(clear_public_cms_cache)

    def _login(self, staff):
        user = User.objects.create_user("care@example.com", password="GoodPass1!", is_staff=staff)
        profile = user.profile
        profile.name = "관리자"
        profile.phone = "01011112222"
        profile.role = Profile.ROLE_ADMIN if staff else Profile.ROLE_MEMBER
        profile.status = Profile.STATUS_ACTIVE
        profile.save()
        self.client.force_login(user)

    def _upload(self):
        upload = SimpleUploadedFile("a.jpg", JPEG, content_type="image/jpeg")
        with patch("cms.views._save_upload", return_value=PHOTO):
            return self.client.post("/staff/content/", {"section": "care_photos", "care_photo_day": upload})

    def test_admin_saves_and_clears_care_photo(self):
        self._login(True)
        self.assertContains(self.client.get("/staff/content/"), "헤리움의 돌봄 사진")
        self._upload()
        self.assertEqual(SiteContent.objects.get(key="care_photo_day").body, PHOTO)
        self.client.post("/staff/content/", {"section": "care_photos", "clear_care_photo_day": "on"})
        self.assertEqual(SiteContent.objects.get(key="care_photo_day").body, "")

    def test_member_cannot_save_care_photo(self):
        self._login(False)
        self.assertEqual(self._upload().status_code, 403)
        self.assertFalse(SiteContent.objects.filter(key="care_photo_day").exists())
