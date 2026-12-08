from django.urls import path
from . import views

app_name = "billing"
urlpatterns = [
    path("invoices/", views.InvoiceListView.as_view(), name="invoice_list"),
    path("invoices/add/", views.InvoiceCreateView.as_view(), name="invoice_add"),
    path("invoices/<int:pk>/", views.InvoiceDetailView.as_view(), name="invoice_detail"),
    path("tariffs/", views.TariffListView.as_view(), name="tariff_list"),
    path("tariffs/add/", views.TariffCreateView.as_view(), name="tariff_add"),
]
