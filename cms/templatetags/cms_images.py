from django import template

register = template.Library()

_UPLOAD = "/image/upload/"


@register.filter
def sized(url, width):
    """Cloudinary 사진은 화면에 필요한 크기로 줄인 주소를, 그 밖의 사진은 원래 주소를 돌려준다."""
    value = str(url or "")
    if "res.cloudinary.com" not in value or _UPLOAD not in value:
        return value
    return value.replace(_UPLOAD, f"{_UPLOAD}c_limit,w_{int(width)},q_auto,f_auto/", 1)
