from django.urls import path
from . import views

urlpatterns = [
    path("api/shorten/", views.shorten_url),
    path("api/analytics/", views.analytics),
    path("<str:alias>/", views.redirect_url),
]