from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .access import accessible_sites, can_manage_site, can_contribute_site, is_read_only_analyst
from .forms import SiteForm, AssetForm, AssetTagForm, SiteMembershipForm
from .models import EnergySite, EnergyAsset, AssetTag, SiteMembership


class SiteListView(LoginRequiredMixin, ListView):
    model = EnergySite
    template_name = "assets/site_list.html"
    context_object_name = "sites"
    paginate_by = 10

    def get_queryset(self):
        queryset = accessible_sites(self.request.user).select_related("owner").prefetch_related("memberships", "assets")
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "")
        if query:
            queryset = queryset.filter(Q(name__icontains=query) | Q(city__icontains=query) | Q(address__icontains=query))
        if status in {"active", "inactive"}:
            queryset = queryset.filter(is_active=(status == "active"))
        order = self.request.GET.get("sort", "name")
        if order not in {"name", "-name", "city", "-capacity_kw"}:
            order = "name"
        return queryset.order_by(order)


class SiteAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        return accessible_sites(self.request.user).select_related("owner")


class SiteManageMixin(SiteAccessMixin, UserPassesTestMixin):
    def test_func(self):
        return can_manage_site(self.request.user, self.get_object())


class SiteDetailView(SiteAccessMixin, DetailView):
    model = EnergySite
    template_name = "assets/site_detail.html"
    context_object_name = "site"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage"] = can_manage_site(self.request.user, self.object)
        context["members"] = self.object.memberships.select_related("user")
        context["assets"] = self.object.assets.prefetch_related("tags")
        return context


class SiteCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = EnergySite
    form_class = SiteForm
    template_name = "assets/site_form.html"

    def test_func(self):
        return not is_read_only_analyst(self.request.user)

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Energy site created successfully.")
        return response

    def get_success_url(self):
        return reverse("assets:site_detail", kwargs={"slug": self.object.slug})


class SiteUpdateView(SiteManageMixin, UpdateView):
    model = EnergySite
    form_class = SiteForm
    template_name = "assets/site_form.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def form_valid(self, form):
        messages.success(self.request, "Site details saved.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("assets:site_detail", kwargs={"slug": self.object.slug})


class SiteDeleteView(SiteManageMixin, DeleteView):
    model = EnergySite
    template_name = "assets/site_confirm_delete.html"
    success_url = reverse_lazy("assets:site_list")
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "This site cannot be deleted while financial records reference it. Archive the site instead.")
            return redirect("assets:site_detail", slug=self.object.slug)
        messages.success(self.request, "Site and its dependent operational records were deleted.")
        return response


class SiteMemberCreateView(SiteManageMixin, CreateView):
    model = SiteMembership
    form_class = SiteMembershipForm
    template_name = "assets/membership_form.html"

    def get_site(self):
        if not hasattr(self, "_site"):
            self._site = get_object_or_404(self.get_queryset(), slug=self.kwargs["slug"])
        return self._site

    def get_object(self, queryset=None):
        return self.get_site()

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["site"] = self.get_site()
        return kwargs

    def form_valid(self, form):
        form.instance.site = self.get_site()
        response = super().form_valid(form)
        messages.success(self.request, "Site access has been granted.")
        return response

    def get_success_url(self):
        return reverse("assets:site_detail", kwargs={"slug": self.get_site().slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["site"] = self.get_site()
        return context


class AssetListView(LoginRequiredMixin, ListView):
    model = EnergyAsset
    template_name = "assets/asset_list.html"
    context_object_name = "assets"
    paginate_by = 12

    def get_queryset(self):
        queryset = EnergyAsset.objects.filter(site__in=accessible_sites(self.request.user)).select_related("site", "assigned_to").prefetch_related("tags")
        asset_type = self.request.GET.get("type", "")
        status = self.request.GET.get("status", "")
        query = self.request.GET.get("q", "").strip()
        if asset_type in dict(EnergyAsset.AssetType.choices):
            queryset = queryset.filter(asset_type=asset_type)
        if status in dict(EnergyAsset.Status.choices):
            queryset = queryset.filter(status=status)
        if query:
            queryset = queryset.filter(Q(name__icontains=query) | Q(serial_number__icontains=query) | Q(site__name__icontains=query))
        return queryset


class AssetCreateView(LoginRequiredMixin, CreateView):
    model = EnergyAsset
    form_class = AssetForm
    template_name = "assets/asset_form.html"

    def get_site(self):
        site = get_object_or_404(accessible_sites(self.request.user), slug=self.kwargs["site_slug"])
        if not can_manage_site(self.request.user, site):
            raise PermissionDenied("Only a site owner or manager can register equipment.")
        return site

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"site": self.get_site(), "user": self.request.user})
        return kwargs

    def form_valid(self, form):
        form.instance.site = self.get_site()
        response = super().form_valid(form)
        messages.success(self.request, "Energy asset registered.")
        return response

    def get_success_url(self):
        return reverse("assets:asset_detail", kwargs={"pk": self.object.pk})


class AssetAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        return EnergyAsset.objects.filter(site__in=accessible_sites(self.request.user)).select_related("site", "assigned_to").prefetch_related("tags")


class AssetManageMixin(AssetAccessMixin, UserPassesTestMixin):
    def test_func(self):
        return can_manage_site(self.request.user, self.get_object().site)


class AssetDetailView(AssetAccessMixin, DetailView):
    model = EnergyAsset
    template_name = "assets/asset_detail.html"
    context_object_name = "asset"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage"] = can_manage_site(self.request.user, self.object.site)
        context["can_contribute"] = can_contribute_site(self.request.user, self.object.site)
        context["recent_readings"] = self.object.readings.all()[:8]
        context["recent_tickets"] = self.object.tickets.all()[:5]
        return context


class AssetUpdateView(AssetManageMixin, UpdateView):
    model = EnergyAsset
    form_class = AssetForm
    template_name = "assets/asset_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"site": self.get_object().site, "user": self.request.user})
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Asset details updated.")
        return response

    def get_success_url(self):
        return reverse("assets:asset_detail", kwargs={"pk": self.object.pk})


class AssetDeleteView(AssetManageMixin, DeleteView):
    model = EnergyAsset
    template_name = "assets/asset_confirm_delete.html"

    def get_success_url(self):
        return reverse("assets:site_detail", kwargs={"slug": self.object.site.slug})


class TagListView(LoginRequiredMixin, ListView):
    model = AssetTag
    template_name = "assets/tag_list.html"
    context_object_name = "tags"


class TagCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = AssetTag
    form_class = AssetTagForm
    template_name = "assets/tag_form.html"
    success_url = reverse_lazy("assets:tag_list")

    def test_func(self):
        return not is_read_only_analyst(self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Asset tag created.")
        return super().form_valid(form)
