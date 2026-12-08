from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from assets.access import accessible_sites
from assets.models import EnergyAsset
from monitoring.models import MeterReading, EnergyAlert
from operations.models import MaintenanceTicket
from core.services import EnergyInsightService


class HomeView(TemplateView):
    template_name = "core/home.html"


class AboutView(TemplateView):
    template_name = "core/about.html"


class GuideView(TemplateView):
    template_name = "core/guide.html"


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sites = accessible_sites(self.request.user)
        assets = EnergyAsset.objects.filter(site__in=sites).select_related("site")
        readings = MeterReading.objects.filter(asset__site__in=sites).select_related("asset", "asset__site")
        alerts = EnergyAlert.objects.filter(asset__site__in=sites, is_acknowledged=False).select_related("asset")
        context.update({
            "sites": sites,
            "assets": assets,
            "recent_readings": readings[:8],
            "open_alerts": alerts[:6],
            "open_alerts_count": alerts.count(),
            "open_tickets": MaintenanceTicket.objects.filter(asset__site__in=sites).exclude(status__in=["resolved", "closed"])[:6],
            "summary": EnergyInsightService.consumption_summary(readings),
            "active_asset_count": assets.filter(status="active").count(),
        })
        return context
