import json

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import Profile
from cms.models import Application


def member(username, phone):
    user = User.objects.create_user(username, email=username, password="GoodPass1!")
    profile = user.profile
    profile.name = "홍길동"
    profile.phone = phone
    profile.role = Profile.ROLE_MEMBER
    profile.status = Profile.STATUS_ACTIVE
    profile.save()
    return user


class ApplicationApiTests(TestCase):
    def post(self, url, body):
        return self.client.post(url, data=json.dumps(body), content_type="application/json")

    def apply_body(self, **extra):
        body = {
            "kind": "consult",
            "name": "홍길동",
            "phone": "01012345678",
            "senior_name": "김어르신",
            "title": "입소 상담",
            "body": "상담을 요청합니다.",
        }
        body.update(extra)
        return body

    def test_apply_rejects_empty_and_script(self):
        empty = self.post("/api/apply/", {"kind": "consult", "name": "", "phone": "01012345678"})
        self.assertEqual(empty.status_code, 400)

        script = self.post("/api/apply/", self.apply_body(name="<script>alert(1)</script>"))
        self.assertEqual(script.status_code, 400)
        self.assertEqual(Application.objects.count(), 0)

    def test_member_can_cancel_own_request_until_it_is_confirmed(self):
        user = member("owner@example.com", "01012345678")
        other = member("other@example.com", "01087654321")
        item = Application.objects.create(
            kind=Application.KIND_CONSULT,
            status=Application.STATUS_RECEIVED,
            user=user,
            name="enc",
            phone="enc",
            senior_name="김어르신",
        )
        self.client.force_login(other)
        denied = self.post(f"/api/applications/{item.id}/cancel/", {"cancel_reason": "취소"})
        self.assertEqual(denied.status_code, 403)

        self.client.force_login(user)
        item.status = Application.STATUS_DONE
        item.save(update_fields=["status"])
        locked = self.post(f"/api/applications/{item.id}/cancel/", {"cancel_reason": "취소"})
        self.assertEqual(locked.status_code, 400)
        item.refresh_from_db()
        self.assertEqual(item.status, Application.STATUS_DONE)

        item.status = Application.STATUS_RECEIVED
        item.save(update_fields=["status"])
        cancelled = self.post(f"/api/applications/{item.id}/cancel/", {"cancel_reason": "일정 변경"})
        self.assertEqual(cancelled.status_code, 200, cancelled.content)
        item.refresh_from_db()
        self.assertEqual(item.status, Application.STATUS_CANCELLED)

    def test_anonymous_cancel_is_not_allowed(self):
        item = Application.objects.create(
            kind=Application.KIND_TOUR,
            status=Application.STATUS_RECEIVED,
            name="enc",
            phone="enc",
            senior_name="김어르신",
        )
        response = self.post(f"/api/applications/{item.id}/cancel/", {"cancel_reason": "취소"})
        self.assertEqual(response.status_code, 302)
