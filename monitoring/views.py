from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from assets.access import accessible_sites, can_manage_site, can_contribute_site
from assets.models import EnergyAsset
from .forms import MeterReadingForm, AlertFilterForm
from .models import MeterReading, EnergyAlert


class ReadingListView(LoginRequiredMixin, ListView):
    model = MeterReading
    template_name = "monitoring/reading_list.html"
    context_object_name = "readings"
    paginate_by = 20

    def get_queryset(self):
        queryset = MeterReading.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "asset__site", "created_by")
        site_id = self.request.GET.get("site", "")
        if site_id.isdigit():
            queryset = queryset.filter(asset__site_id=int(site_id))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sites"] = accessible_sites(self.request.user)
        return context


class ReadingCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = MeterReading
    form_class = MeterReadingForm
    template_name = "monitoring/reading_form.html"

    def test_func(self):
        asset = self.get_asset()
        return can_contribute_site(self.request.user, asset.site)

    def get_asset(self):
        return get_object_or_404(EnergyAsset.objects.filter(site__in=accessible_sites(self.request.user)), pk=self.kwargs["asset_pk"])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"asset": self.get_asset(), "user": self.request.user})
        return kwargs

    def form_valid(self, form):
        form.instance.asset = self.get_asset()
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Meter reading recorded. Power-quality checks have been queued.")
        return response

    def get_success_url(self):
        return reverse("monitoring:reading_detail", kwargs={"pk": self.object.pk})


class ReadingAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        return MeterReading.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "asset__site", "created_by")


class ReadingManageMixin(ReadingAccessMixin, UserPassesTestMixin):
    def test_func(self):
        return can_manage_site(self.request.user, self.get_object().asset.site)


class ReadingDetailView(ReadingAccessMixin, DetailView):
    model = MeterReading
    template_name = "monitoring/reading_detail.html"
    context_object_name = "reading"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage"] = can_manage_site(self.request.user, self.object.asset.site)
        return context


class ReadingUpdateView(ReadingManageMixin, UpdateView):
    model = MeterReading
    form_class = MeterReadingForm
    template_name = "monitoring/reading_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"asset": self.get_object().asset, "user": self.request.user})
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Meter reading updated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("monitoring:reading_detail", kwargs={"pk": self.object.pk})


class ReadingDeleteView(ReadingManageMixin, DeleteView):
    model = MeterReading
    template_name = "monitoring/reading_confirm_delete.html"
    success_url = reverse_lazy("monitoring:reading_list")


class AlertListView(LoginRequiredMixin, ListView):
    model = EnergyAlert
    template_name = "monitoring/alert_list.html"
    context_object_name = "alerts"
    paginate_by = 20

    def get_queryset(self):
        queryset = EnergyAlert.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "asset__site")
        form = AlertFilterForm(self.request.GET)
        if form.is_valid():
            severity = form.cleaned_data.get("severity")
            acknowledged = form.cleaned_data.get("acknowledged")
            if severity:
                queryset = queryset.filter(severity=severity)
            if acknowledged:
                queryset = queryset.filter(is_acknowledged=(acknowledged == "true"))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = AlertFilterForm(self.request.GET or None)
        return context


class AlertDetailView(LoginRequiredMixin, DetailView):
    model = EnergyAlert
    template_name = "monitoring/alert_detail.html"
    context_object_name = "alert"

    def get_queryset(self):
        return EnergyAlert.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "reading")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage"] = can_manage_site(self.request.user, self.object.asset.site)
        return context


class AlertAcknowledgeView(LoginRequiredMixin, View):
    def post(self, request, pk):
        alert = get_object_or_404(EnergyAlert.objects.filter(asset__site__in=accessible_sites(request.user)), pk=pk)
        if not can_manage_site(request.user, alert.asset.site):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        alert.is_acknowledged = True
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save(update_fields=["is_acknowledged", "acknowledged_by", "acknowledged_at", "updated_at"])
        messages.success(request, "Alert acknowledged.")
        return HttpResponseRedirect(reverse("monitoring:alert_detail", kwargs={"pk": alert.pk}))
