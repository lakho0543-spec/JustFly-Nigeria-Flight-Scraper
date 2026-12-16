import random
from .engines import BaseAirlineScraper
from typing import Dict

class GreenAfricaScraper(BaseAirlineScraper):
    """Scraper for Green Africa Airways"""
    
    def search(self, search_params: Dict) -> Dict:
        """Return mock flight data for testing"""
        result = {
            'airline': self.config['name'],
            'airline_key': self.config['key'],
            'success': True,
            'data': self._generate_mock_flights(search_params),
            'error': None,
            'search_time': random.uniform(1.5, 3.5)
        }
        return result
    
    def _generate_mock_flights(self, params):
        """Generate mock flight data"""
        flights = {
            'departure': []
        }
        
        # Generate 1-2 mock flights
        num_flights = random.randint(1, 2)
        
        for i in range(num_flights):
            flight = {
                'flight_number': f"Q9{random.randint(100, 999)}",
                'departure': {
                    'time': f"{10 + i*4:02d}:00",
                    'city': params['from'].split('(')[0].strip(),
                    'date': params['departure_date']
                },
                'arrival': {
                    'time': f"{11 + i*4:02d}:15",
                    'city': params['to'].split('(')[0].strip(),
                    'date': params['departure_date']
                },
                'fares': [
                    {'type': 'Economy', 'price': f"₦{random.randint(30000, 45000):,}"},
                ]
            }
            flights['departure'].append(flight)
        
        return flights