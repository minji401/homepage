import json

from django.contrib.auth.models import User
from django.test import TransactionTestCase

from accounts.models import SharedUser
from accounts.shared_users import ensure_shared_schema


def signup_body(**extra):
    body = {
        "email": "member@example.com",
        "password": "GoodPass1!",
        "passwordConfirm": "GoodPass1!",
        "name": "홍길동",
        "phone": "01012345678",
        "agree": True,
        "age14": True,
    }
    body.update(extra)
    return body


class AuthApiTests(TransactionTestCase):
    databases = {"default", "shared"}

    def setUp(self):
        ensure_shared_schema()
        SharedUser.objects.using("shared").all().delete()
        User.objects.all().delete()

    def post(self, url, body):
        return self.client.post(url, data=json.dumps(body), content_type="application/json")

    def test_signup_login_and_logout(self):
        created = self.post("/accounts/signup/", signup_body(phone="01011110001"))
        self.assertEqual(created.status_code, 200, created.content)
        self.assertTrue(created.json()["ok"])
        self.assertTrue(User.objects.filter(username="member@example.com").exists())

        self.post("/accounts/logout/", {})
        me = self.client.get("/accounts/me/")
        self.assertFalse(me.json()["authenticated"])

        logged = self.post("/accounts/login/", {"id": "member@example.com", "password": "GoodPass1!"})
        self.assertEqual(logged.status_code, 200, logged.content)
        self.assertTrue(logged.json()["ok"])
        self.assertTrue(self.client.get("/accounts/me/").json()["authenticated"])

    def test_signup_rejects_bad_password_and_duplicate_email(self):
        bad = self.post(
            "/accounts/signup/",
            signup_body(phone="01011110002", password="short", passwordConfirm="short"),
        )
        self.assertEqual(bad.status_code, 400)
        self.assertFalse(bad.json()["ok"])

        first = self.post("/accounts/signup/", signup_body(phone="01011110002"))
        self.assertEqual(first.status_code, 200, first.content)
        again = self.post("/accounts/signup/", signup_body(phone="01011110002"))
        self.assertEqual(again.status_code, 400)
        self.assertIn("이메일", again.json()["message"])

    def test_login_rejects_wrong_password(self):
        self.post("/accounts/signup/", signup_body(phone="01011110003"))
        self.post("/accounts/logout/", {})
        wrong = self.post("/accounts/login/", {"id": "member@example.com", "password": "WrongPass1!"})
        self.assertEqual(wrong.status_code, 400)
        self.assertFalse(wrong.json()["ok"])
