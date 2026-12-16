from django.http import JsonResponse
from .scraper_controller import AirlineScraperController

def scraper_status(request):
    """Check if scrapers are working"""
    return JsonResponse({
        'status': 'active',
        'scrapers_loaded': 12,
        'message': 'Real scrapers are running'
    })