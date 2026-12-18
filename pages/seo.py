"""검색엔진용 페이지 정보 한 곳 관리.

각 공개 페이지의 제목(title)과 설명(description)을 여기서 정한다.
템플릿의 <title>과 공통 머리말(site_head.html)의 메타태그, sitemap.xml이 모두 이 표를 쓴다.
"""
from django.conf import settings

BRAND = "헤리움 케어센터"

# 경로: (제목, 설명)
PAGES = {
    "/main.html": (
        "영천 헤리움케어센터 | 요양원·주야간보호·방문요양",
        "경상북도 영천시 헤리움케어센터 공식 홈페이지입니다. 요양원, 주야간보호, 방문요양 등 노인장기요양 서비스와 시설 소개, 이용 절차 및 입소 상담을 안내합니다.",
    ),
    "/about/about.html": (
        "인사말 | 영천 헤리움 케어센터",
        "영천 헤리움 케어센터 인사말입니다. 장기요양 시설급여(요양원)와 재가급여(주야간보호·방문요양)를 함께 운영하며 어르신의 안전한 일상을 돕습니다.",
    ),
    "/about/facility.html": (
        "시설 둘러보기 | 영천 헤리움 케어센터",
        "영천시 역전로 16 헤리움 케어센터의 생활실, 프로그램실, 식당, 재활치료실 등 층별 시설과 시설 사진을 소개합니다.",
    ),
    "/about/location.html": (
        "오시는 길 | 영천 헤리움 케어센터",
        "경상북도 영천시 역전로 16(완산동) 헤리움 케어센터의 위치와 버스·기차·주차 안내, 상담 전화번호를 안내합니다.",
    ),
    "/about/organization.html": (
        "조직표 | 헤리움 케어센터",
        "헤리움 케어센터의 원장과 간호·요양·사회복지·영양·재활팀 조직 구성을 안내합니다.",
    ),
    "/about/disclosure.html": (
        "경영공시 | 헤리움 케어센터",
        "헤리움 케어센터의 일반현황, 임직원 현황, 기관 운영 등 장기요양기관 경영공시 내용을 안내합니다.",
    ),
    "/about/system.html": (
        "노인장기요양보험 제도소개 | 헤리움 케어센터",
        "노인장기요양보험 제도의 목적과 이용 대상, 장기요양급여의 종류를 알기 쉽게 안내합니다.",
    ),
    "/about/partners.html": (
        "협력기관 | 헤리움 케어센터",
        "헤리움 케어센터와 함께 어르신의 진료와 지역 돌봄을 잇는 의료·복지 협력기관을 소개합니다.",
    ),
    "/service/nighttime.html": (
        "영천 주야간보호 | 헤리움 케어센터",
        "영천 헤리움 케어센터 주야간보호는 낮 동안 센터에서 지내고 저녁에 귀가하는 서비스입니다. 일반형과 치매전담 주야간보호의 하루 일과와 프로그램을 안내합니다.",
    ),
    "/service/nursing.html": (
        "영천 요양원 | 헤리움 케어센터",
        "영천 헤리움 케어센터 요양원은 24시간 입소 생활과 치매전담형 유닛을 함께 운영합니다. 맞춤형 케어와 하루 생활 시간표, 월간 프로그램을 안내합니다.",
    ),
    "/service/home_visit.html": (
        "영천 방문요양 | 헤리움 케어센터",
        "요양보호사가 어르신 가정을 방문해 신체활동, 가사활동, 인지활동, 말벗 같은 정서 지원을 제공하는 헤리움 케어센터 방문요양 서비스를 안내합니다.",
    ),
    "/service/home_bath.html": (
        "방문목욕 | 헤리움 케어센터",
        "요양보호사 2명이 어르신 가정을 방문해 욕조를 활용한 목욕을 돕는 헤리움 케어센터 방문목욕 서비스와 진행 순서를 안내합니다.",
    ),
    "/service/dementia.html": (
        "치매·재활 프로그램 | 영천 헤리움 케어센터",
        "영천 헤리움 케어센터의 치매특화 프로그램입니다. 주야간보호와 요양원에서 인지 자극, 재활, 일상생활 프로그램을 진행합니다.",
    ),
    "/service/monthly.html": (
        "맞춤형 케어 일정표 | 헤리움 케어센터",
        "헤리움 케어센터 요양원과 주야간보호의 월별 프로그램 시간표를 확인할 수 있습니다.",
    ),
    "/service/medical.html": (
        "의료기·복지용구 안내 | 헤리움 케어센터",
        "어르신 생활에 필요한 복지용구, 일반 의료기, 장애인 용품 구입 안내입니다. 헤리움 케어센터와 같은 건물의 현대 의료기에서 안내합니다.",
    ),
    "/admission/procedure.html": (
        "서비스 이용 절차 | 헤리움 케어센터",
        "헤리움 케어센터 요양원 입소와 주야간보호의 이용 대상, 상담부터 계약까지의 이용 절차와 필요 서식을 안내합니다.",
    ),
    "/admission/fees.html": (
        "이용 요금 및 급여 안내 | 헤리움 케어센터",
        "요양원(시설급여)과 주야간보호 등 장기요양 급여의 본인부담 기준과 상급 침실 이용료를 안내합니다.",
    ),
    "/admission/status.html": (
        "이용 현황 | 헤리움 케어센터",
        "헤리움 케어센터 요양원과 주야간보호의 정원, 현원, 이용 가능 인원, 대기 인원을 안내합니다.",
    ),
    "/admission/waitlist.html": (
        "대기자 명단 조회 | 헤리움 케어센터",
        "입소·주야간보호 대기 순번을 어르신 성함으로 조회합니다.",
    ),
    "/admission/period.html": (
        "장기요양등급 신청 안내 | 헤리움 케어센터",
        "국민건강보험공단에 노인장기요양 등급을 신청하는 방법과 절차를 단계별로 안내합니다.",
    ),
    "/admission/tour.html": (
        "시설 방문·견학 신청 | 헤리움 케어센터",
        "헤리움 케어센터의 생활실, 프로그램실, 식당 등을 둘러보는 평일 예약제 시설 견학을 안내하고 신청을 받습니다.",
    ),
    "/admission/requirements.html": (
        "입소 준비물 및 유의사항 | 헤리움 케어센터",
        "헤리움 케어센터 요양원 입소 당일 준비물과 면회·외출 수칙 등 입소 전에 알아 두실 내용을 안내합니다.",
    ),
    "/volunteer/intro.html": (
        "자원봉사 안내·신청 | 헤리움 케어센터",
        "말벗, 프로그램 보조, 위문 공연 등 헤리움 케어센터의 자원봉사 활동을 안내하고 신청을 받습니다.",
    ),
    "/volunteer/application.html": (
        "후원 안내 | 헤리움 케어센터",
        "물품 후원과 지정기탁 등 헤리움 케어센터 어르신을 위한 후원 방법을 안내합니다.",
    ),
    "/community/notice.html": (
        "공지사항 | 헤리움 케어센터",
        "헤리움 케어센터의 운영 소식과 안내 사항을 알려 드립니다.",
    ),
    "/community/gallery.html": (
        "활동 갤러리 | 헤리움 케어센터",
        "헤리움 케어센터 주야간보호, 요양원, 가정방문급여 어르신들의 활동 사진을 소개합니다.",
    ),
    "/community/menu.html": (
        "주간 식단표 | 헤리움 케어센터",
        "헤리움 케어센터 어르신 식사의 주간 식단표를 안내합니다.",
    ),
    "/community/faq.html": (
        "자주 묻는 질문 | 헤리움 케어센터",
        "헤리움 케어센터 입소, 면회, 이용 요금 등에 대해 자주 묻는 질문과 답변을 모았습니다.",
    ),
    "/community/inquiry.html": (
        "1:1 상담 및 문의 | 헤리움 케어센터",
        "헤리움 케어센터 입소, 주야간보호, 방문요양 상담을 온라인으로 신청하실 수 있습니다.",
    ),
    "/privacy.html": (
        "개인정보처리방침 | 헤리움 케어센터",
        "헤리움 케어센터 홈페이지가 개인정보를 수집·이용·보관하는 기준을 안내합니다.",
    ),
    "/terms.html": (
        "이용약관 | 헤리움 케어센터",
        "헤리움 케어센터 홈페이지 이용 조건과 회원 서비스 이용에 관한 약관입니다.",
    ),
    "/search.html": ("통합검색 | 헤리움 케어센터", "헤리움 케어센터 홈페이지 통합검색입니다."),
    "/sitemap.html": ("전체 메뉴 | 헤리움 케어센터", "헤리움 케어센터 홈페이지의 전체 메뉴입니다."),
    "/login.html": ("로그인 | 헤리움 케어센터", ""),
    "/signup.html": ("회원가입 | 헤리움 케어센터", ""),
    "/find-account.html": ("아이디·비밀번호 찾기 | 헤리움 케어센터", ""),
    "/reset-password.html": ("비밀번호 재설정 | 헤리움 케어센터", ""),
    "/guardian.html": ("보호자 | 헤리움 케어센터", ""),
    "/mypage.html": ("마이페이지 | 헤리움 케어센터", ""),
    "/mypage/": ("마이페이지 | 헤리움 케어센터", ""),
}

# 검색 결과에 나오지 않게 할 페이지 (링크는 따라가도 됨)
# - 로그인·회원·마이페이지: 개인 화면
# - 대기자 명단: 성함으로 조회하는 화면이라 본문이 거의 없음
# - 통합검색·전체 메뉴: 다른 페이지로 가는 길잡이 화면
NOINDEX = {
    "/login.html", "/signup.html", "/find-account.html", "/reset-password.html",
    "/guardian.html", "/mypage.html", "/mypage/", "/account.html",
    "/admission/waitlist.html", "/search.html", "/sitemap.html",
}

# 글이 하나도 없으면 "아직 없습니다"만 보이는 게시판. 글이 생기면 자동으로 다시 검색에 나온다.
BOARD_PAGES = {
    "/community/notice.html": "notice",
    "/community/gallery.html": "gallery",
    "/community/menu.html": "menu",
    "/community/faq.html": "faq",
}


def site_url():
    return getattr(settings, "SITE_URL", "https://heriumcare.com").rstrip("/")


def board_is_empty(path):
    slug = BOARD_PAGES.get(path)
    if not slug:
        return False
    try:
        from cms.models import Post

        return not Post.objects.filter(board__slug=slug, is_hidden=False).exists()
    except Exception:
        return False


def indexable_paths():
    """sitemap.xml에 넣을 공개 페이지 (검색 제외·빈 게시판 빼고)."""
    return [p for p in PAGES if p not in NOINDEX and not board_is_empty(p)]


def breadcrumb(path, title=None):
    from cms.site_menu import SITE_MENU, _PARENT_PAGES

    crumbs = [("홈", "/main.html")]
    lookup = _PARENT_PAGES.get(path, path)
    for section in SITE_MENU:
        for page in section["pages"]:
            if page["url"] == lookup:
                crumbs.append((section["name"], section["url"]))
                if lookup != path:
                    crumbs.append((page["name"], page["url"]))
                    name = (PAGES.get(path) or (title or "",))[0].split(" | ")[0]
                    crumbs.append((title or name, path))
                else:
                    crumbs.append((page["name"], path))
                return crumbs
    return crumbs if path == "/main.html" else []


def page_seo(path):
    if path == "/":
        path = "/main.html"
    title, description = PAGES.get(path, ("", ""))
    if not title:
        return None
    noindex = path in NOINDEX or board_is_empty(path)
    return {
        "path": path,
        "title": title,
        "description": description,
        "robots": "noindex, follow" if noindex else "index, follow",
        "canonical": site_url() + path,
        "type": "website",
        "breadcrumb": [] if noindex else breadcrumb(path),
    }


def seo(request):
    """템플릿에서 {{ seo.title }} 등으로 쓴다. 글 상세 화면은 뷰에서 seo를 따로 넘긴다."""
    path = getattr(request, "path", "") or ""
    if path.startswith(("/staff/", "/api/", "/accounts/")):
        return {}
    data = page_seo(path)
    return {"seo": data} if data else {}
