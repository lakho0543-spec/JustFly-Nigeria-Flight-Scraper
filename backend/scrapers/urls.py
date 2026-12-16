from django.urls import path
from . import views

urlpatterns = [
    path('status/', views.scraper_status, name='scraper-status'),
]