import logging
import time
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from typing import Dict, List
from .engines import BaseAirlineScraper

logger = logging.getLogger(__name__)

class CraneAirlineScraper(BaseAirlineScraper):
    """REAL scraper for Crane.aero airlines (Air Peace, Arik Air, Aero, Ibom Air, NG Eagle)"""
    
    def search(self, search_params: Dict) -> Dict:
        """REAL search implementation"""
        result = {
            'airline': self.config['name'],
            'airline_key': self.config['key'],
            'success': False,
            'data': None,
            'error': None,
            'search_time': None
        }
        
        import time as timer
        start_time = timer.time()
        
        try:
            self.logger.info(f"🔍 Starting REAL scrape of {self.config['name']}")
            
            # Special handling for Air Peace
            if self.config['key'] == 'airpeace':
                return self._search_air_peace(search_params)
            
            # Setup driver
            self.driver = self.setup_driver()
            self.driver.get(self.config['url'])
            self.random_wait(2, 3)
            
            # Handle Cloudflare if present
            if self.cloudflare_handler.handle(self.driver):
                self.logger.info("Cloudflare challenge solved")
                self.random_wait(2, 3)
            
            # Fill and submit form
            self._fill_form(search_params)
            self._submit_search()
            
            # Extract results
            flights = self._extract_results(search_params)
            
            result['success'] = True
            result['data'] = flights
            self.logger.info(f"✅ Successfully scraped {self.config['name']}")
            
        except Exception as e:
            self.logger.error(f"❌ Error scraping {self.config['name']}: {e}")
            result['error'] = str(e)
            
        finally:
            self.cleanup()
            result['search_time'] = round(timer.time() - start_time, 2)
            
        return result
    
    def _search_air_peace(self, search_params):
        """Special handler for Air Peace using seleniumbase"""
        result = {
            'airline': self.config['name'],
            'airline_key': self.config['key'],
            'success': False,
            'data': None,
            'error': None
        }
        
        try:
            from seleniumbase import Driver
            self.logger.info("Using seleniumbase for Air Peace")
            
            self.driver = Driver(uc=True, headless=True)
            self.driver.uc_open_with_reconnect(self.config['url'], 5)
            
            # Handle Cloudflare
            try:
                self.driver.uc_gui_click_captcha()
                self.random_wait(2, 3)
            except:
                pass
            
            # Fill and submit
            self._fill_form(search_params)
            self._submit_search()
            
            # Extract results
            flights = self._extract_results(search_params)
            
            result['success'] = True
            result['data'] = flights
            
        except Exception as e:
            self.logger.error(f"Air Peace error: {e}")
            result['error'] = str(e)
        finally:
            if self.driver:
                self.driver.quit()
        
        return result
    
    def _fill_form(self, params):
        """Fill the REAL search form"""
        try:
            # Wait for form
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "trip-type-wrapper"))
            )
            
            # Set trip type
            if params.get('trip_type') == 'one-way':
                self.driver.execute_script('document.querySelector("label[for=\'one-way\']")?.click();')
                self.random_wait()
            
            # Get airport codes
            dep_code = self.extract_airport_code(params['from'])
            arr_code = self.extract_airport_code(params['to'])
            
            # Select departure
            dep_select = Select(self.driver.find_element(By.ID, "firstDepPort"))
            for option in dep_select.options:
                if dep_code in option.text:
                    dep_select.select_by_value(option.get_attribute('value'))
                    self.logger.info(f"Selected departure: {option.text}")
                    break
            self.random_wait()
            
            # Select arrival
            arr_select = Select(self.driver.find_element(By.ID, "firstArrPort"))
            for option in arr_select.options:
                if arr_code in option.text:
                    arr_select.select_by_value(option.get_attribute('value'))
                    self.logger.info(f"Selected arrival: {option.text}")
                    break
            self.random_wait()
            
            # Set dates
            dep_date = params['departure_date']
            self.driver.execute_script(f"""
                document.getElementById('oneWayDepartureDate').value = '{dep_date}';
                document.getElementById('oneWayDepartureDate').dispatchEvent(new Event('change'));
            """)
            
            if params.get('trip_type') == 'round-trip' and params.get('return_date'):
                ret_date = params['return_date']
                self.driver.execute_script(f"""
                    document.getElementById('roundTripDepartureDate').value = '{ret_date}';
                    document.getElementById('roundTripDepartureDate').dispatchEvent(new Event('change'));
                """)
            
            # Set passengers
            passengers = params.get('passengers', {})
            self.driver.execute_script(f"""
                document.getElementById('adultCount-desktop').value = '{passengers.get('adults', 1)}';
                document.getElementById('childCount-desktop').value = '{passengers.get('children', 0)}';
                document.getElementById('infantCount-desktop').value = '{passengers.get('infants', 0)}';
            """)
            
        except Exception as e:
            self.logger.error(f"Error filling form: {e}")
            raise
    
    def _submit_search(self):
        """Submit the search"""
        try:
            search_btn = WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "js-submit-button"))
            )
            search_btn.click()
            
            # Wait for results
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.ID, "availability-flight-table-0"))
            )
            self.random_wait(2, 3)
            
        except Exception as e:
            self.logger.error(f"Error submitting search: {e}")
            raise
    
    def _extract_results(self, params):
        """Extract REAL flight data"""
        results = {}
        
        try:
            # Extract departure flights
            dep_flights = self._extract_flights_table("availability-flight-table-0")
            if dep_flights:
                results['departure'] = dep_flights
            
            # Extract return flights
            if params.get('trip_type') == 'round-trip':
                try:
                    ret_flights = self._extract_flights_table("availability-flight-table-1")
                    if ret_flights:
                        results['return'] = ret_flights
                except:
                    pass
            
            return results if results else None
            
        except Exception as e:
            self.logger.error(f"Error extracting results: {e}")
            return None
    
    def _extract_flights_table(self, table_id):
        """Extract REAL flights from table"""
        flights = []
        
        try:
            table = self.driver.find_element(By.ID, table_id)
            soup = BeautifulSoup(table.get_attribute('outerHTML'), 'html.parser')
            
            # Find all flight rows
            flight_rows = soup.select('.js-journey')
            
            for row in flight_rows:
                flight = self._parse_flight_row(row)
                if flight:
                    flights.append(flight)
                    
        except Exception as e:
            self.logger.error(f"Error extracting table {table_id}: {e}")
        
        return flights
    
    def _parse_flight_row(self, row):
        """Parse REAL flight data from HTML"""
        try:
            # Get flight number
            flight_no = row.select_one('.flight-no')
            if not flight_no:
                return None
            
            # Get route blocks
            route_blocks = row.select('.desktop-route-block .info-block')
            if len(route_blocks) < 2:
                return None
            
            dep_block = route_blocks[0]
            arr_block = route_blocks[-1]
            
            # Extract times and cities
            dep_time = dep_block.select_one('.time')
            dep_city = dep_block.select_one('.port')
            dep_date = dep_block.select_one('.date')
            
            arr_time = arr_block.select_one('.time')
            arr_city = arr_block.select_one('.port')
            arr_date = arr_block.select_one('.date')
            
            # Extract fares
            fares = []
            fare_items = row.select('.branded-fare-item, .fare-item')
            
            fare_types = ['Economy', 'Premium', 'Business']
            
            for i, fare in enumerate(fare_items[:3]):
                if fare.select_one('.no-seat-text'):
                    continue
                    
                price_elem = fare.select_one('.currency, .price-block, .price-best-offer')
                if price_elem:
                    price = price_elem.text.strip().replace('From', '').strip()
                    fares.append({
                        'type': fare_types[i] if i < len(fare_types) else f'Class {i+1}',
                        'price': price
                    })
            
            return {
                'flight_number': flight_no.text.strip(),
                'departure': {
                    'time': dep_time.text.strip() if dep_time else None,
                    'city': dep_city.text.strip() if dep_city else None,
                    'date': dep_date.text.strip() if dep_date else None,
                },
                'arrival': {
                    'time': arr_time.text.strip() if arr_time else None,
                    'city': arr_city.text.strip() if arr_city else None,
                    'date': arr_date.text.strip() if arr_date else None,
                },
                'fares': fares
            }
            
        except Exception as e:
            self.logger.warning(f"Error parsing flight: {e}")
            return None