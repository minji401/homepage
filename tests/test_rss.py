import xml.etree.ElementTree as ET

from django.core.cache import cache
from django.test import TestCase

from cms.models import Board, Post, ensure_site_info


class RssFeedTests(TestCase):
    def setUp(self):
        cache.clear()
        ensure_site_info()
        Post.objects.all().delete()
        self.notice, _ = Board.objects.get_or_create(slug="notice", defaults={"name": "공지사항"})
        self.review, _ = Board.objects.get_or_create(slug="review", defaults={"name": "이용후기"})

    def tearDown(self):
        cache.clear()

    def feed(self):
        res = self.client.get("/rss.xml", secure=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn("application/rss+xml", res["Content-Type"])
        self.assertIn("utf-8", res["Content-Type"].lower())
        return res, ET.fromstring(res.content)

    def test_valid_rss_with_required_fields(self):
        post = Post.objects.create(board=self.notice, title="설 연휴 면회 & 안내 <공지>", body="<p>연휴 기간 <strong>면회</strong> 시간</p>")
        res, root = self.feed()
        self.assertEqual(root.tag, "rss")
        self.assertEqual(root.get("version"), "2.0")
        channel = root.find("channel")
        self.assertEqual(channel.findtext("link"), "https://heriumcare.com/main.html")
        item = channel.find("item")
        url = f"https://heriumcare.com/community/post/{post.id}/"
        self.assertEqual(item.findtext("title"), "설 연휴 면회 & 안내 <공지>")
        self.assertEqual(item.findtext("link"), url)
        self.assertEqual(item.findtext("guid"), url)
        self.assertIn("<strong>면회</strong>", item.findtext("description"))
        self.assertTrue(item.findtext("pubDate"))

    def test_hidden_and_private_boards_are_excluded(self):
        Post.objects.create(board=self.notice, title="숨긴 공지", body="x", is_hidden=True)
        Post.objects.create(board=self.review, title="보호자 후기", body="x")
        Post.objects.create(board=self.notice, title="공개 공지", body="x")
        _, root = self.feed()
        titles = [i.findtext("title") for i in root.iter("item")]
        self.assertEqual(titles, ["공개 공지"])

    def test_feed_updates_on_new_and_edited_post(self):
        _, root = self.feed()
        self.assertEqual(list(root.iter("item")), [])
        post = Post.objects.create(board=self.notice, title="처음 제목", body="x")
        _, root = self.feed()
        self.assertEqual(root.find("channel/item").findtext("title"), "처음 제목")
        post.title = "고친 제목"
        post.save()
        _, root = self.feed()
        self.assertEqual(root.find("channel/item").findtext("title"), "고친 제목")

    def test_head_links_to_feed(self):
        html = self.client.get("/main.html", secure=True).content.decode()
        self.assertIn('<link rel="alternate" type="application/rss+xml" title="헤리움 케어센터 소식" href="https://heriumcare.com/rss.xml">', html)
