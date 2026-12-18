from django import template

from cms.richtext import render_rich, rich_plain

register = template.Library()


@register.filter(name="rich")
def rich_filter(value, mode=""):
    return render_rich(value, paragraphs=(mode == "p"))


@register.filter(name="plain")
def plain_filter(value):
    return rich_plain(value)
