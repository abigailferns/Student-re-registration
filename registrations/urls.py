from django.urls import path
from . import views

urlpatterns = [
    path('', views.registration_form, name='registration_form'),
    path('track/', views.track_registration, name='track_registration'),
]