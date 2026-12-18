from django.http import HttpResponse
from django.utils.cache import patch_cache_control
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView


@method_decorator(ensure_csrf_cookie, name="dispatch")
class SitePageView(TemplateView):
    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        patch_cache_control(response, no_cache=True, no_store=True, must_revalidate=True, max_age=0)
        return response


def robots_txt(_request):
    from pages.seo import site_url

    # 관리자 화면은 로그인으로 막혀 있다. robots.txt는 누구나 볼 수 있으므로
    # 숨겨 둔 관리자 주소는 여기 적지 않는다.
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /staff/\n"
        "Disallow: /accounts/\n"
        "Disallow: /mypage/\n"
        "Disallow: /mypage.html\n"
        "Disallow: /api/\n"
        "Disallow: /locked/\n"
        "Disallow: /search.html?\n"
        "\n"
        f"Sitemap: {site_url()}/sitemap.xml\n"
        "\n"
        # Daum 웹마스터도구 사이트 소유 확인 (지우면 Daum 등록이 풀릴 수 있음)
        "#DaumWebMasterTool:172e9686624fc856a9c470f20dd80c28b97b2fbd57ae1c957296843d685bb4d1:51hRLgTJBLVdxbR1mhmmuw==\n"
    )
    return HttpResponse(body, content_type="text/plain; charset=utf-8")
