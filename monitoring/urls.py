from django.urls import path
from . import views

app_name = "monitoring"
urlpatterns = [
    path("readings/", views.ReadingListView.as_view(), name="reading_list"),
    path("assets/<int:asset_pk>/readings/add/", views.ReadingCreateView.as_view(), name="reading_add"),
    path("readings/<int:pk>/", views.ReadingDetailView.as_view(), name="reading_detail"),
    path("readings/<int:pk>/edit/", views.ReadingUpdateView.as_view(), name="reading_edit"),
    path("readings/<int:pk>/delete/", views.ReadingDeleteView.as_view(), name="reading_delete"),
    path("alerts/", views.AlertListView.as_view(), name="alert_list"),
    path("alerts/<int:pk>/", views.AlertDetailView.as_view(), name="alert_detail"),
    path("alerts/<int:pk>/acknowledge/", views.AlertAcknowledgeView.as_view(), name="alert_acknowledge"),
]
