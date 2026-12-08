from django.urls import path
from . import views

app_name = "assets"
urlpatterns = [
    path("sites/", views.SiteListView.as_view(), name="site_list"),
    path("sites/add/", views.SiteCreateView.as_view(), name="site_add"),
    path("sites/<slug:slug>/", views.SiteDetailView.as_view(), name="site_detail"),
    path("sites/<slug:slug>/edit/", views.SiteUpdateView.as_view(), name="site_edit"),
    path("sites/<slug:slug>/delete/", views.SiteDeleteView.as_view(), name="site_delete"),
    path("sites/<slug:slug>/members/add/", views.SiteMemberCreateView.as_view(), name="member_add"),
    path("assets/", views.AssetListView.as_view(), name="asset_list"),
    path("sites/<slug:site_slug>/assets/add/", views.AssetCreateView.as_view(), name="asset_add"),
    path("assets/<int:pk>/", views.AssetDetailView.as_view(), name="asset_detail"),
    path("assets/<int:pk>/edit/", views.AssetUpdateView.as_view(), name="asset_edit"),
    path("assets/<int:pk>/delete/", views.AssetDeleteView.as_view(), name="asset_delete"),
    path("tags/", views.TagListView.as_view(), name="tag_list"),
    path("tags/add/", views.TagCreateView.as_view(), name="tag_add"),
]
