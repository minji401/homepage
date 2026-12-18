from django.contrib.sitemaps import Sitemap

from cms.models import Post
from pages.seo import indexable_paths, site_url


class _CanonicalHost(Sitemap):
    """어느 주소로 들어와도 대표 주소(https://heriumcare.com)로 적는다. canonical과 같게."""

    protocol = "https"

    def get_domain(self, site=None):
        return site_url().split("://", 1)[-1]


class PublicPageSitemap(_CanonicalHost):
    """공개 페이지. 주소·제외 목록은 pages/seo.py 한 곳에서 관리한다."""

    protocol = "https"

    def items(self):
        return indexable_paths()

    def location(self, item):
        return item

    def priority(self, item):
        return 1.0 if item == "/main.html" else 0.7


class NoticeSitemap(_CanonicalHost):
    protocol = "https"
    priority = 0.5

    def items(self):
        try:
            return list(
                Post.objects.filter(board__slug="notice", is_hidden=False).order_by("-created_at")[:50]
            )
        except Exception:
            return []

    def location(self, item):
        return f"/community/post/{item.id}/"

    def lastmod(self, item):
        return getattr(item, "updated_at", None) or getattr(item, "created_at", None)


SITEMAPS = {
    "pages": PublicPageSitemap,
    "notices": NoticeSitemap,
}
