
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("export/csv/", views.export_csv, name="export_csv"),
    path("export/excel/", views.export_excel, name="export_excel"),
    path("registrations/", views.registration_list, name="registration_list"),
    path(
    "registrations/<int:registration_id>/",
    views.registration_detail,
    name="registration_detail"
),
    path(
    "registrations/<int:registration_id>/update-status/",
    views.update_registration_status,
    name="update_registration_status"
),
]
