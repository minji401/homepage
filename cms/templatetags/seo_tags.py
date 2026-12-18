"""공통 머리말의 검색엔진용 태그(description, robots, canonical, OG, 구조화 데이터)."""
import json

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

from pages.seo import BRAND, site_url

register = template.Library()


def _abs(url):
    url = (url or "").strip()
    if not url:
        return ""
    if url.startswith(("http://", "https://")):
        return url
    if url.startswith("//"):
        return "https:" + url
    return site_url() + "/" + url.lstrip("/")


def _jsonld(data):
    text = json.dumps(data, ensure_ascii=False, indent=2)
    # </script> 등이 끼어들지 않도록
    text = text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def _organization(context):
    info = context.get("info") or {}
    base = site_url()
    name = info.get("center_name") or BRAND
    data = {
        "@context": "https://schema.org",
        "@type": "NursingHome",
        "@id": base + "/main.html#organization",
        "name": name,
        "alternateName": ["헤리움케어센터", "영천 헤리움케어센터"],
        "description": "경상북도 영천시에서 요양원, 주야간보호(치매전담 포함), 방문요양·방문목욕을 운영하는 노인장기요양기관입니다.",
        "url": base + "/main.html",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "역전로 16 (완산동 1081-5)",
            "addressLocality": "영천시",
            "addressRegion": "경상북도",
            "addressCountry": "KR",
        },
        "areaServed": "경상북도 영천시",
        "knowsAbout": ["요양원", "주야간보호", "치매전담 주야간보호", "방문요양", "방문목욕", "노인장기요양보험"],
    }
    logo = _abs(context.get("site_logo"))
    if logo:
        data["logo"] = logo
    photo = _abs(context.get("hero_photo"))
    if photo or logo:
        data["image"] = photo or logo
    if info.get("phone"):
        data["telephone"] = info["phone"]
    if info.get("fax"):
        data["faxNumber"] = info["fax"]
    email = (info.get("email") or "").strip()
    # 예시 주소(info@example.com 등)는 구조화 데이터에 넣지 않는다
    if email and "example." not in email.lower():
        data["email"] = email
    same_as = [u for u in (info.get("blog_url"), info.get("instagram_url")) if (u or "").startswith("http")]
    if same_as:
        data["sameAs"] = same_as
    return data


def _breadcrumb(items):
    base = site_url()
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": base + url}
            for i, (name, url) in enumerate(items, start=1)
        ],
    }


@register.simple_tag(takes_context=True)
def seo_meta(context):
    seo = context.get("seo")
    if not seo:
        return ""
    title = seo.get("title") or BRAND
    desc = seo.get("description") or ""
    image = _abs(context.get("hero_photo")) or _abs(context.get("site_logo"))
    lines = []
    if desc:
        lines.append(f'<meta name="description" content="{escape(desc)}">')
    lines.append(f'<meta name="robots" content="{escape(seo.get("robots") or "index, follow")}">')
    if seo.get("canonical"):
        lines.append(f'<link rel="canonical" href="{escape(seo["canonical"])}">')
    lines += [
        f'<meta property="og:type" content="{escape(seo.get("type") or "website")}">',
        f'<meta property="og:site_name" content="{BRAND}">',
        '<meta property="og:locale" content="ko_KR">',
        f'<meta property="og:title" content="{escape(title)}">',
    ]
    if desc:
        lines.append(f'<meta property="og:description" content="{escape(desc)}">')
    if seo.get("canonical"):
        lines.append(f'<meta property="og:url" content="{escape(seo["canonical"])}">')
    if image:
        lines.append(f'<meta property="og:image" content="{escape(image)}">')
    lines.append('<meta name="twitter:card" content="summary_large_image">')
    lines.append(f'<link rel="alternate" type="application/rss+xml" title="{BRAND} 소식" href="{site_url()}/rss.xml">')
    if seo.get("path") == "/main.html":
        lines.append(_jsonld(_organization(context)))
    crumbs = seo.get("breadcrumb") or []
    if len(crumbs) > 1 and seo.get("path") != "/main.html":
        lines.append(_jsonld(_breadcrumb(crumbs)))
    return mark_safe("\n    ".join(lines))
