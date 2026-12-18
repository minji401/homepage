import json
import re

from django.core.cache import cache
from django.test import TestCase

from cms.models import Board, Post, ensure_site_info
from pages.seo import NOINDEX, PAGES


def head(html):
    return html.split("</head>", 1)[0]


class SeoTests(TestCase):
    def setUp(self):
        cache.clear()
        ensure_site_info()

    def tearDown(self):
        cache.clear()

    def get(self, path):
        return self.client.get(path, secure=True)

    def test_every_public_page_has_unique_title_description_and_canonical(self):
        titles, descs = set(), set()
        for path in PAGES:
            if path in NOINDEX or path == "/mypage/":
                continue
            res = self.get(path)
            self.assertEqual(res.status_code, 200, path)
            h = head(res.content.decode())
            title = re.search(r"<title>([^<]*)</title>", h).group(1)
            desc = re.findall(r'<meta name="description" content="([^"]*)"', h)
            self.assertEqual(len(desc), 1, path)
            self.assertIn(f'<link rel="canonical" href="https://heriumcare.com{path}">', h)
            self.assertIn('property="og:title"', h)
            self.assertIn('<html lang="ko">', res.content.decode())
            self.assertNotIn(title, titles, path)
            self.assertNotIn(desc[0], descs, path)
            titles.add(title)
            descs.add(desc[0])

    def test_main_keeps_naver_tag_and_has_valid_jsonld(self):
        h = head(self.get("/main.html").content.decode())
        self.assertIn('name="naver-site-verification"', h)
        self.assertIn("<title>영천 헤리움케어센터 | 요양원·주야간보호·방문요양</title>", h)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        self.assertEqual(data["@type"], "NursingHome")
        self.assertEqual(data["address"]["addressLocality"], "영천시")

    def test_sub_page_has_breadcrumb(self):
        h = head(self.get("/service/nursing.html").content.decode())
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))
        self.assertEqual(data["@type"], "BreadcrumbList")
        self.assertEqual([i["name"] for i in data["itemListElement"]], ["홈", "서비스 안내", "요양원"])

    def test_private_pages_are_noindex(self):
        for path in ("/login.html", "/signup.html", "/admission/waitlist.html", "/search.html"):
            h = head(self.get(path).content.decode())
            self.assertIn('<meta name="robots" content="noindex, follow">', h, path)

    def test_empty_board_is_noindex_and_left_out_of_sitemap(self):
        Post.objects.filter(board__slug="notice").delete()
        h = head(self.get("/community/notice.html").content.decode())
        self.assertIn('content="noindex, follow"', h)
        self.assertNotIn("/community/notice.html", self.get("/sitemap.xml").content.decode())
        board, _ = Board.objects.get_or_create(slug="notice", defaults={"name": "공지사항"})
        Post.objects.create(board=board, title="설 연휴 면회 안내", body="연휴 기간 면회 시간을 안내합니다.")
        h = head(self.get("/community/notice.html").content.decode())
        self.assertIn('content="index, follow"', h)
        self.assertIn("/community/notice.html", self.get("/sitemap.xml").content.decode())

    def test_post_page_meta(self):
        board, _ = Board.objects.get_or_create(slug="notice", defaults={"name": "공지사항"})
        post = Post.objects.create(board=board, title="설 연휴 면회 안내", body="<p>연휴 기간 <strong>면회</strong> 시간을 안내합니다.</p>")
        h = head(self.get(f"/community/post/{post.id}/").content.decode())
        self.assertIn("<title>설 연휴 면회 안내 | 공지사항 | 헤리움 케어센터</title>", h)
        self.assertIn('content="연휴 기간 면회 시간을 안내합니다."', h)
        self.assertIn(f'href="https://heriumcare.com/community/post/{post.id}/"', h)

    def test_sitemap_has_only_indexable_pages(self):
        xml = self.get("/sitemap.xml").content.decode()
        locs = re.findall(r"<loc>([^<]*)</loc>", xml)
        self.assertEqual(len(locs), len(set(locs)))
        self.assertIn("https://heriumcare.com/main.html", locs)
        for bad in ("https://heriumcare.com/", "https://heriumcare.com/login.html",
                    "https://heriumcare.com/admission/waitlist.html", "https://heriumcare.com/search.html"):
            self.assertNotIn(bad, locs)

    def test_status_codes(self):
        res = self.get("/")
        self.assertEqual(res.status_code, 301)
        self.assertEqual(res["Location"], "/main.html")
        for path in ("/no-such-page", "/about/no.html", "/community/post/999999/", "/index.html"):
            self.assertEqual(self.get(path).status_code, 404, path)

    def test_robots(self):
        body = self.get("/robots.txt").content.decode()
        self.assertIn("Sitemap: https://heriumcare.com/sitemap.xml", body)
        self.assertIn("Disallow: /staff/", body)
        self.assertNotIn("herium_control", body)
        self.assertNotIn("Disallow: /img", body)
        self.assertTrue(body.rstrip("\n").endswith(
            "#DaumWebMasterTool:172e9686624fc856a9c470f20dd80c28b97b2fbd57ae1c957296843d685bb4d1:51hRLgTJBLVdxbR1mhmmuw=="
        ))

    def test_no_empty_alt_on_main(self):
        html = self.get("/main.html").content.decode()
        self.assertNotIn('alt=""', html)

    def test_placeholder_email_not_in_jsonld(self):
        from cms.models import SiteContent

        SiteContent.objects.filter(key="email").update(body="info@example.com")
        cache.clear()
        h = head(self.get("/main.html").content.decode())
        self.assertNotIn("example.com", h)
