from django.urls import path
from . import views

app_name = "operations"
urlpatterns = [
    path("tickets/", views.TicketListView.as_view(), name="ticket_list"),
    path("assets/<int:asset_pk>/tickets/add/", views.TicketCreateView.as_view(), name="ticket_add"),
    path("tickets/<int:pk>/", views.TicketDetailView.as_view(), name="ticket_detail"),
    path("tickets/<int:pk>/edit/", views.TicketUpdateView.as_view(), name="ticket_edit"),
    path("tickets/<int:pk>/delete/", views.TicketDeleteView.as_view(), name="ticket_delete"),
]
