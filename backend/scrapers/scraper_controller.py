import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Generator
from django.conf import settings
from .constants import AIRLINES_CONFIG
from .crane_scraper import CraneAirlineScraper
from .videcom_scraper import VidecomAirlineScraper
from .overland_scraper import OverlandScraper
from .valuejet_scraper import ValueJetScraper
from .greenafrica_scraper import GreenAfricaScraper
from .xejet_scraper import XeJetScraper
from .route_database import get_airlines_for_route, get_day_of_week
import time

logger = logging.getLogger(__name__)

class AirlineScraperController:
    """Main controller for coordinating all REAL airline scrapers"""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or settings.SCRAPER_SETTINGS.get('MAX_WORKERS', 3)
        self.logger = logger
        
    def search_all(self, search_params: Dict, airline_keys: List[str] = None) -> Generator:
        """
        Search all specified airlines concurrently with REAL scrapers
        Yields results as they come in
        """
        # Filter airlines to search
        airlines_to_search = self._get_airlines_to_search(search_params, airline_keys)
        
        if not airlines_to_search:
            self.logger.warning("No airlines to search")
            return
        
        self.logger.info(f"🚀 Searching {len(airlines_to_search)} airlines with REAL scrapers")
        
        # Sort by priority
        airlines_to_search.sort(key=lambda x: x.get('priority', 999))
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all search tasks
            future_to_airline = {
                executor.submit(self._search_single_airline, airline, search_params): airline
                for airline in airlines_to_search
            }
            
            # Yield results as they complete
            for future in as_completed(future_to_airline):
                airline = future_to_airline[future]
                try:
                    result = future.result(timeout=120)  # 2 minute timeout for real scraping
                    yield airline['key'], result
                except Exception as e:
                    self.logger.error(f"Error searching {airline['name']}: {e}")
                    yield airline['key'], {
                        'success': False,
                        'error': str(e),
                        'data': None,
                        'airline': airline['name']
                    }
    
    def _get_airlines_to_search(self, search_params: Dict, airline_keys: List[str] = None) -> List[Dict]:
        """Get list of airlines to search based on route and day"""
        if airline_keys and len(airline_keys) > 0:
            # Filter by specified airline keys
            return [a for a in AIRLINES_CONFIG if a['key'] in airline_keys]
        else:
            # Use intelligent routing based on route database
            return self._filter_by_route(search_params)
    
    def _filter_by_route(self, search_params: Dict) -> List[Dict]:
        """Filter airlines that actually operate on this route"""
        day = get_day_of_week(search_params['departure_date'])
        operating_airlines = get_airlines_for_route(
            search_params['from'],
            search_params['to'],
            day
        )
        
        # Always include all airlines for major routes
        is_major_route = any([
            "Lagos" in search_params['from'] and "Abuja" in search_params['to'],
            "Abuja" in search_params['from'] and "Lagos" in search_params['to'],
        ])
        
        if is_major_route:
            return AIRLINES_CONFIG
        
        # Filter by operating airlines
        return [a for a in AIRLINES_CONFIG if a['name'] in operating_airlines]
    
    def _search_single_airline(self, airline_config: Dict, search_params: Dict) -> Dict:
        """Search a single airline using appropriate REAL scraper"""
        start_time = time.time()
        
        try:
            # Select scraper based on airline group
            if airline_config['group'].value == 'crane_aero':
                scraper = CraneAirlineScraper(airline_config)
            elif airline_config['group'].value in ['videcom', 'xejet']:
                scraper = VidecomAirlineScraper(airline_config)
            elif airline_config['group'].value == 'overland':
                scraper = OverlandScraper(airline_config)
            elif airline_config['group'].value == 'valuejet':
                scraper = ValueJetScraper(airline_config)
            elif airline_config['group'].value == 'greenafrica':
                scraper = GreenAfricaScraper(airline_config)
            else:
                scraper = CraneAirlineScraper(airline_config)
            
            # Perform REAL search
            result = scraper.search(search_params)
            result['search_time'] = round(time.time() - start_time, 2)
            return result
            
        except Exception as e:
            self.logger.error(f"Error in _search_single_airline for {airline_config['name']}: {e}")
            return {
                'success': False,
                'error': str(e),
                'data': None,
                'airline': airline_config['name'],
                'airline_key': airline_config['key'],
                'search_time': round(time.time() - start_time, 2)
            }