from django.contrib.auth.models import User
from django.test import TestCase

from cms.models import Board, Post


class PostStateTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("boss3", password="x-long-pass-123", is_staff=True, is_superuser=True)
        self.client.force_login(self.admin)
        self.board, _ = Board.objects.get_or_create(slug="gallery", defaults={"name": "갤러리"})
        self.post = Post.objects.create(board=self.board, title="사진", body="x", is_hidden=True, is_pinned=True)

    def set_state(self, state):
        self.client.post(f"/staff/posts/{self.post.id}/", {"action": "state", "state": state}, secure=True)
        self.post.refresh_from_db()
        return self.post.is_hidden, self.post.is_pinned

    def test_three_states(self):
        self.assertEqual(self.set_state("pinned"), (False, True))
        self.assertEqual(self.set_state("hidden"), (True, False))
        self.assertEqual(self.set_state("public"), (False, False))
        self.assertEqual(self.set_state("nonsense"), (False, False))

    def test_bulk_states_and_delete(self):
        other = Post.objects.create(board=self.board, title="둘째", body="x")
        ids = [self.post.id, other.id]
        self.client.post("/staff/posts/gallery/bulk/", {"ids": ids, "bulk": "pinned"}, secure=True)
        self.assertEqual(set(Post.objects.filter(id__in=ids).values_list("is_hidden", "is_pinned")), {(False, True)})
        self.client.post("/staff/posts/gallery/bulk/", {"ids": ids, "bulk": "hidden"}, secure=True)
        self.assertEqual(set(Post.objects.filter(id__in=ids).values_list("is_hidden", "is_pinned")), {(True, False)})
        self.client.post("/staff/posts/gallery/bulk/", {"ids": ids, "bulk": "delete"}, secure=True)
        self.assertFalse(Post.objects.filter(id__in=ids).exists())

    def test_single_delete(self):
        self.client.post(f"/staff/posts/{self.post.id}/", {"action": "delete"}, secure=True)
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_list_shows_current_state(self):
        html = self.client.get("/staff/posts/gallery/", secure=True).content.decode()
        self.assertIn('value="hidden" class="is-on is-hidden"', html)
        self.assertIn(f'id="post-del-{self.post.id}"', html)
