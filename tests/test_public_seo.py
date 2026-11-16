from django.test import TestCase


class PublicSeoTests(TestCase):
    def test_robots_hides_private_paths_and_points_at_sitemap(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode("utf-8")
        self.assertIn("Disallow: /api/", body)
        self.assertIn("Disallow: /accounts/", body)
        self.assertIn("Sitemap: https://heriumcare.com/sitemap.xml", body)

    def test_sitemap_is_xml(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        self.assertIn("xml", response["Content-Type"])
        self.assertIn(b"<urlset", response.content)
