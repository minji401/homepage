import logging
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from .models import (
    CARE_PHOTOS,
    SITE_FIELD_GROUPS,
    USAGE_AS_OF_KEY,
    Banner,
    DailyMenu,
    Popup,
    Post,
    SearchTerm,
    SiteContent,
    UsageStat,
    care_photo_key,
    ensure_site_info,
    ensure_usage_stats,
)

logger = logging.getLogger("herium")

PUBLIC_CMS_CACHE_KEY = "herium:public_cms:v2"
PUBLIC_CMS_CACHE_TTL = 60


def clear_public_cms_cache():
    try:
        cache.delete(PUBLIC_CMS_CACHE_KEY)
    except Exception:
        pass


def is_staff_upload(url):
    value = (url or "").split("?")[0].strip()
    if not value:
        return False
    if "/img/" in value or value.startswith("img/"):
        return False
    return (
        value.startswith("/uploads/")
        or "cloudinary.com" in value
        or value.startswith("http://")
        or value.startswith("https://")
    )


def _img_version():
    newest = 0
    try:
        folders = [Path(settings.BASE_DIR) / "img", Path(settings.MEDIA_ROOT) / "brand"]
        for folder in folders:
            if not folder.exists():
                continue
            for item in folder.iterdir():
                if item.is_file():
                    newest = max(newest, int(item.stat().st_mtime))
    except OSError:
        pass
    return str(newest or 1)


def _active_popup():
    try:
        popup = (
            Popup.objects.filter(is_active=True)
            .exclude(image="")
            .order_by("-updated_at", "-id")
            .first()
        )
        if popup is None:
            popup = Popup.objects.filter(is_active=True).order_by("-updated_at", "-id").first()
        if popup and popup.image and not popup.image.startswith(("http://", "https://", "/")):
            popup.image = "/" + popup.image
        if popup and popup.image and not is_staff_upload(popup.image):
            popup.image = ""
        return popup
    except Exception:
        logger.exception("cms popup load failed")
        return None


def _default_context():
    return {
        "cms": {},
        "info": {},
        "site_logo": "/img/logo.png",
        "site_logo_footer": "/img/logo2.png",
        "hero_photo": "",
        "care_photos": {},
        "cms_popup": None,
        "cms_banners": [],
        "cms_notices": [],
        "cms_keywords": [],
        "cms_notice_posts": [],
        "cms_faq_posts": [],
        "cms_menu_posts": [],
        "cms_has_gallery": False,
        "cms_gallery": {"night": [], "nursing": [], "home": []},
        "cms_gallery_slides": [],
        "usage": {},
        "usage_day_total": 0,
        "usage_as_of": "",
        "diet_days": [],
        "img_v": "1",
    }


def _site_info_from_contents(contents):
    info = {}
    for _title, fields in SITE_FIELD_GROUPS:
        for key, _label, default in fields:
            info[key] = contents.get(key) if key in contents else default
    if not info.get("company"):
        info["company"] = info.get("center_name") or "헤리움 케어센터"
    return info


def public_cms(request):
    path = getattr(request, "path", "") or ""
    if path.startswith("/staff/") or path.startswith("/api/"):
        return _default_context()

    cached = cache.get(PUBLIC_CMS_CACHE_KEY)
    if cached is not None:
        return dict(cached)

    context = _default_context()
    try:
        if not UsageStat.objects.exists():
            usage = ensure_usage_stats()
        else:
            usage = {item.slug: item for item in UsageStat.objects.all()}

        contents = dict(SiteContent.objects.values_list("key", "body"))
        if not contents:
            ensure_site_info()
            contents = dict(SiteContent.objects.values_list("key", "body"))
        info = _site_info_from_contents(contents)

        gallery_qs = list(
            Post.objects.filter(board__slug="gallery", is_hidden=False).order_by("-created_at")[:60]
        )
        gallery = [
            item
            for item in gallery_qs
            if is_staff_upload(item.image) or any(is_staff_upload(url) for url in item.image_list())
        ]
        grouped = {"night": [], "nursing": [], "home": []}
        for item in gallery:
            key = item.category if item.category in grouped else "nursing"
            grouped[key].append(item)
        gallery_slides = [item for item in gallery if is_staff_upload(item.image)][:12]
        hero_photo = (contents.get("hero_photo") or "").strip()
        if hero_photo and not is_staff_upload(hero_photo):
            hero_photo = ""
        care_photos = {}
        for slug, _name in CARE_PHOTOS:
            photo = (contents.get(care_photo_key(slug)) or "").strip()
            if is_staff_upload(photo):
                care_photos[slug] = photo
        hero_path = hero_photo.split("?")[0]
        banners = []
        for banner in Banner.objects.filter(is_active=True).order_by("sort_order", "id"):
            image = (banner.image or "").split("?")[0]
            if hero_path and image and image == hero_path:
                continue
            if is_staff_upload(image):
                banners.append(banner)
        day_total = 0
        if usage.get("day_general"):
            day_total += usage["day_general"].capacity
        if usage.get("day_dementia"):
            day_total += usage["day_dementia"].capacity
        today = timezone.localdate()
        diet = list(
            DailyMenu.objects.filter(date__gte=today - timedelta(days=3), date__lte=today + timedelta(days=14))
        )
        if not diet:
            diet = list(reversed(list(DailyMenu.objects.order_by("-date")[:10])))
        notice_posts = list(
            Post.objects.filter(board__slug="notice", is_hidden=False).order_by("-is_pinned", "-created_at")[:50]
        )
        faq_posts = list(Post.objects.filter(board__slug="faq", is_hidden=False)[:50])
        menu_posts = list(
            Post.objects.filter(board__slug="menu", is_hidden=False).order_by("-is_pinned", "-created_at")[:50]
        )
        keywords = list(SearchTerm.objects.filter(is_recommended=True).order_by("recommend_order", "keyword")[:12])
        context.update(
            {
                "cms": contents,
                "info": info,
                "site_logo": contents.get("logo") or "/img/logo.png",
                "site_logo_footer": contents.get("logo_footer") or "/img/logo2.png",
                "hero_photo": hero_photo,
                "care_photos": care_photos,
                "cms_popup": _active_popup(),
                "cms_banners": banners,
                "cms_notices": notice_posts[:4],
                "cms_keywords": keywords,
                "cms_notice_posts": notice_posts,
                "cms_faq_posts": faq_posts,
                "cms_menu_posts": menu_posts,
                "cms_gallery": grouped,
                "cms_gallery_slides": gallery_slides,
                "cms_has_gallery": bool(gallery),
                "usage": usage,
                "usage_day_total": day_total,
                "usage_as_of": contents.get(USAGE_AS_OF_KEY) or "2026년 9월 15일",
                "diet_days": [item.as_banner() for item in diet],
                "img_v": _img_version(),
            }
        )
        cache.set(PUBLIC_CMS_CACHE_KEY, context, PUBLIC_CMS_CACHE_TTL)
    except Exception:
        logger.exception("public_cms failed")
        context["cms_popup"] = context.get("cms_popup") or _active_popup()
        context["img_v"] = _img_version()
    return dict(context)
