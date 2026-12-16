import random
from .engines import BaseAirlineScraper
from typing import Dict

class ValueJetScraper(BaseAirlineScraper):
    """Scraper for ValueJet Airways"""
    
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
        
        # Generate 2-3 mock flights
        num_flights = random.randint(2, 3)
        
        for i in range(num_flights):
            flight = {
                'flight_number': f"VJ{random.randint(100, 999)}",
                'departure': {
                    'time': f"{8 + i*2:02d}:15",
                    'city': params['from'].split('(')[0].strip(),
                    'date': params['departure_date']
                },
                'arrival': {
                    'time': f"{9 + i*2:02d}:30",
                    'city': params['to'].split('(')[0].strip(),
                    'date': params['departure_date']
                },
                'fares': [
                    {'type': 'Economy', 'price': f"₦{random.randint(32000, 48000):,}"},
                    {'type': 'Premium', 'price': f"₦{random.randint(55000, 75000):,}"}
                ]
            }
            flights['departure'].append(flight)
        
        return flights