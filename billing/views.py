from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView
from assets.access import accessible_sites, can_manage_site, is_read_only_analyst
from .models import EnergyInvoice, EnergyTariff
from .forms import InvoiceForm, TariffForm


class InvoiceListView(LoginRequiredMixin, ListView):
    model = EnergyInvoice
    template_name = "billing/invoice_list.html"
    context_object_name = "invoices"
    paginate_by = 15

    def get_queryset(self):
        queryset = EnergyInvoice.objects.filter(site__in=accessible_sites(self.request.user)).select_related("site", "created_by")
        status = self.request.GET.get("status", "")
        if status in dict(EnergyInvoice.Status.choices):
            queryset = queryset.filter(status=status)
        return queryset


class InvoiceDetailView(LoginRequiredMixin, DetailView):
    model = EnergyInvoice
    template_name = "billing/invoice_detail.html"
    context_object_name = "invoice"

    def get_queryset(self):
        return EnergyInvoice.objects.filter(site__in=accessible_sites(self.request.user)).select_related("site", "created_by")


class InvoiceCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = EnergyInvoice
    form_class = InvoiceForm
    template_name = "billing/invoice_form.html"

    def test_func(self):
        return not is_read_only_analyst(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Invoice created. The total has been calculated automatically.")
        return response

    def get_success_url(self):
        return reverse("billing:invoice_detail", kwargs={"pk": self.object.pk})


class TariffListView(LoginRequiredMixin, ListView):
    model = EnergyTariff
    template_name = "billing/tariff_list.html"
    context_object_name = "tariffs"

    def get_queryset(self):
        return EnergyTariff.objects.filter(site__in=accessible_sites(self.request.user)).select_related("site", "created_by")


class TariffCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = EnergyTariff
    form_class = TariffForm
    template_name = "billing/tariff_form.html"
    success_url = reverse_lazy("billing:tariff_list")

    def test_func(self):
        return not is_read_only_analyst(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Energy tariff saved.")
        return super().form_valid(form)
