from django.urls import path
from .views import HomeView, DashboardView, AboutView, GuideView

app_name = "core"
urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("about/", AboutView.as_view(), name="about"),
    path("guide/", GuideView.as_view(), name="guide"),
]
