from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from assets.access import accessible_sites, can_manage_site, can_contribute_site, is_read_only_analyst
from assets.models import EnergyAsset
from .forms import MaintenanceTicketForm
from .models import MaintenanceTicket


class TicketListView(LoginRequiredMixin, ListView):
    model = MaintenanceTicket
    template_name = "operations/ticket_list.html"
    context_object_name = "tickets"
    paginate_by = 15

    def get_queryset(self):
        queryset = MaintenanceTicket.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "asset__site", "opened_by", "assigned_to")
        status = self.request.GET.get("status", "")
        priority = self.request.GET.get("priority", "")
        if status in dict(MaintenanceTicket.Status.choices):
            queryset = queryset.filter(status=status)
        if priority in dict(MaintenanceTicket.Priority.choices):
            queryset = queryset.filter(priority=priority)
        return queryset


class TicketCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = MaintenanceTicket
    form_class = MaintenanceTicketForm
    template_name = "operations/ticket_form.html"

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
        form.instance.opened_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Maintenance ticket submitted.")
        return response

    def get_success_url(self):
        return reverse("operations:ticket_detail", kwargs={"pk": self.object.pk})


class TicketAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        return MaintenanceTicket.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "asset__site", "opened_by", "assigned_to").prefetch_related("watchers")


class TicketDetailView(TicketAccessMixin, DetailView):
    model = MaintenanceTicket
    template_name = "operations/ticket_detail.html"
    context_object_name = "ticket"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage"] = can_manage_site(self.request.user, self.object.asset.site)
        context["can_edit"] = (
            not is_read_only_analyst(self.request.user)
            and (context["can_manage"] or self.object.opened_by_id == self.request.user.pk)
        )
        return context


class TicketManageMixin(TicketAccessMixin, UserPassesTestMixin):
    def test_func(self):
        ticket = self.get_object()
        return not is_read_only_analyst(self.request.user) and (can_manage_site(self.request.user, ticket.asset.site) or ticket.opened_by_id == self.request.user.pk)


class TicketUpdateView(TicketManageMixin, UpdateView):
    model = MaintenanceTicket
    form_class = MaintenanceTicketForm
    template_name = "operations/ticket_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"asset": self.get_object().asset, "user": self.request.user})
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Maintenance ticket updated.")
        return response

    def get_success_url(self):
        return reverse("operations:ticket_detail", kwargs={"pk": self.object.pk})


class TicketDeleteView(TicketManageMixin, DeleteView):
    model = MaintenanceTicket
    template_name = "operations/ticket_confirm_delete.html"
    success_url = reverse_lazy("operations:ticket_list")
