from django import template

register = template.Library()

@register.filter
def filesizeformat_total(documents):
    return "0 bytes"

@register.filter
def latest_upload_date(documents):
    return None

@register.filter
def unique_uploaders_count(documents):
    return 0

@register.filter
def split(value, arg):
    return []

@register.filter
def get_file_icon(filename):
    return 'fa-file'

@register.filter
def can_preview(filename):
    return False

@register.filter
def get_file_type_color(filename):
    return 'text-muted'

@register.filter
def previewable_count(documents):
    return 0

@register.filter
def downloadable_count(documents):
    return 0

