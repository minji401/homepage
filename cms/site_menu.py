"""홈페이지 메뉴 한 곳 관리: 머리말, 하위 페이지 메뉴 줄에서 함께 쓴다."""

_MENU = [
    ("about", "기관 소개", [
        ("about", "인사말"),
        ("facility", "시설 둘러보기"),
        ("location", "오시는 길"),
        ("organization", "조직표"),
        ("disclosure", "경영공시"),
        ("system", "제도소개"),
        ("partners", "협력기관"),
    ]),
    ("service", "서비스 안내", [
        ("nighttime", "주야간보호"),
        ("nursing", "요양원"),
        ("home_visit", "가정방문급여"),
        ("medical", "의료기"),
    ]),
    ("admission", "이용 방법", [
        ("procedure", "서비스 이용 절차"),
        ("fees", "이용 요금 및 급여 안내"),
        ("status", "이용 현황"),
        ("waitlist", "대기자 명단"),
        ("period", "장기요양등급 신청 안내"),
        ("tour", "시설 방문/견학 신청"),
        ("requirements", "입소 준비물 및 유의사항"),
    ]),
    ("volunteer", "사랑나눔", [
        ("intro", "자원봉사"),
        ("application", "후원"),
    ]),
    ("community", "기관 소식", [
        ("notice", "공지사항"),
        ("gallery", "활동 갤러리"),
        ("menu", "주간 식단표"),
        ("faq", "자주 묻는 질문"),
        ("inquiry", "1:1 상담 및 문의"),
    ]),
]

SITE_MENU = [
    {
        "slug": slug,
        "name": name,
        "url": f"/{slug}/{pages[0][0]}.html",
        "pages": [{"name": label, "url": f"/{slug}/{page}.html"} for page, label in pages],
    }
    for slug, name, pages in _MENU
]

# 메뉴에는 없지만 다른 메뉴에 딸린 페이지
_PARENT_PAGES = {
    "/service/home_bath.html": "/service/home_visit.html",
    "/service/dementia.html": "/service/nursing.html",
    "/service/monthly.html": "/service/nursing.html",
}


def _waiting_count():
    from .models import Application

    return Application.objects.filter(status__in=Application.OPEN_STATUSES).count()


def site_menu(request):
    path = getattr(request, "path", "") or ""
    section = path.strip("/").split("/")[0]
    return {
        "site_menu": SITE_MENU,
        "current_section": section,
        "current_page": _PARENT_PAGES.get(path, path),
        # 함수로 넘겨 관리자 화면에서 실제로 쓸 때만 조회한다.
        "staff_waiting_count": _waiting_count,
    }
