from decimal import Decimal, InvalidOperation
from django import template

register = template.Library()


@register.filter(name="kwh")
def format_kwh(value):
    try:
        return f"{Decimal(value):,.2f} kWh"
    except (InvalidOperation, TypeError, ValueError):
        return "0.00 kWh"


@register.filter(name="eur")
def format_eur(value):
    try:
        return f"€{Decimal(value):,.2f}"
    except (InvalidOperation, TypeError, ValueError):
        return "€0.00"


@register.filter(name="status_class")
def status_class(value):
    normalized = str(value).lower()
    return {
        "active": "success", "open": "warning", "in_progress": "info",
        "resolved": "success", "closed": "secondary", "critical": "danger",
        "high": "danger", "medium": "warning", "low": "success", "paid": "success",
        "overdue": "danger", "draft": "secondary",
    }.get(normalized, "secondary")


@register.simple_tag
def site_asset_count(site):
    return site.assets.count()
