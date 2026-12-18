"""네이버 서치어드바이저 제출용 RSS 2.0 피드 (/rss.xml).

공개 게시판(공지사항·활동 갤러리·식단표·자주 묻는 질문)의 숨기지 않은 글만 담는다.
이용후기처럼 보호자가 쓴 글이 들어갈 수 있는 게시판은 넣지 않는다.
글을 올리거나 고치면 다음 요청부터 바로 반영된다 (따로 저장해 두는 파일이 없음).
"""
from django.contrib.syndication.views import Feed
from django.utils.feedgenerator import Rss201rev2Feed
from django.utils.html import escape

from cms.models import Post
from cms.richtext import render_rich
from pages.seo import BRAND, site_url

FEED_BOARDS = ("notice", "gallery", "menu", "faq")
FEED_LIMIT = 30


class _Rss(Rss201rev2Feed):
    content_type = "application/rss+xml; charset=utf-8"


class LatestPostsFeed(Feed):
    feed_type = _Rss
    title = f"{BRAND} 소식"
    description = "영천 헤리움 케어센터의 공지사항, 활동 사진, 식단표, 자주 묻는 질문 새 글입니다."
    language = "ko"

    def link(self):
        return site_url() + "/main.html"

    def feed_url(self):
        return site_url() + "/rss.xml"

    def items(self):
        return list(
            Post.objects.select_related("board")
            .filter(board__slug__in=FEED_BOARDS, is_hidden=False)
            .order_by("-created_at")[:FEED_LIMIT]
        )

    def item_title(self, item):
        return item.title

    def item_link(self, item):
        return f"{site_url()}/community/post/{item.id}/"

    def item_guid(self, item):
        return self.item_link(item)

    item_guid_is_permalink = True

    def item_description(self, item):
        html = str(render_rich(item.body or "", paragraphs=True))
        photos = []
        for url in item.image_list():
            absolute = url if url.startswith(("http://", "https://")) else site_url() + "/" + url.lstrip("/")
            photos.append(f'<p><img src="{escape(absolute)}" alt="{escape(item.title)}"></p>')
        return "".join(photos) + html

    def item_pubdate(self, item):
        return item.created_at

    def item_updateddate(self, item):
        return item.updated_at

    def item_categories(self, item):
        return [item.board.name] if item.board_id else []
