from django.urls import path
from . import views

urlpatterns = [
    # Health check
    path('health/', views.HealthCheckView.as_view(), name='health-check'),
    
    # Airline routes
    path('airlines/', views.AirlineListView.as_view(), name='airline-list'),
    path('routes/', views.RouteListView.as_view(), name='route-list'),
    
    # Search endpoints - REAL SEARCH
    path('search/stream/', views.StreamSearchView.as_view(), name='stream-search'),
    
    # Schedule management
    path('schedule/', views.ScheduleView.as_view(), name='schedule'),
]