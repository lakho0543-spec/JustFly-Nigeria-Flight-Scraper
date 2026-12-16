import logging
import time
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from typing import Dict, List
from .engines import BaseAirlineScraper

logger = logging.getLogger(__name__)

class OverlandScraper(BaseAirlineScraper):
    """REAL scraper for Overland Airways"""
    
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
            
            # Setup driver
            self.driver = self.setup_driver()
            self.driver.get(self.config['url'])
            self.random_wait(3, 4)
            
            # Handle cookie popup
            self._handle_cookies()
            
            # Fill form
            self._fill_form(search_params)
            
            # Submit search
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
    
    def _handle_cookies(self):
        """Handle cookie consent"""
        try:
            cookie_btn = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".cookiesbtn-primary"))
            )
            cookie_btn.click()
            self.random_wait()
        except:
            pass
    
    def _fill_form(self, params):
        """Fill Overland search form"""
        try:
            # Set trip type
            if params.get('trip_type') == 'one-way':
                one_way = self.driver.find_element(By.CSS_SELECTOR, "input[value='OW']")
                one_way.click()
                self.random_wait()
            
            # Get city names (without codes)
            dep_city = self.extract_city_name(params['from']).upper()
            arr_city = self.extract_city_name(params['to']).upper()
            
            # Select departure city
            from_input = self.driver.find_element(By.ID, "flightFrom")
            from_input.click()
            self.random_wait()
            
            # Choose from dropdown
            self.driver.execute_script(f"""
                var items = document.querySelectorAll('.eac-item');
                for(var i=0; i<items.length; i++) {{
                    if(items[i].textContent.includes('{dep_city}')) {{
                        items[i].click();
                        break;
                    }}
                }}
            """)
            self.random_wait()
            
            # Select arrival city
            to_input = self.driver.find_element(By.ID, "flightTo")
            to_input.click()
            self.random_wait()
            
            self.driver.execute_script(f"""
                var items = document.querySelectorAll('.eac-item');
                for(var i=0; i<items.length; i++) {{
                    if(items[i].textContent.includes('{arr_city}')) {{
                        items[i].click();
                        break;
                    }}
                }}
            """)
            self.random_wait()
            
            # Format dates
            dep_date = self._format_date(params['departure_date'])
            self.driver.execute_script(f"document.getElementById('flightDepart').value = '{dep_date}';")
            
            if params.get('trip_type') == 'round-trip' and params.get('return_date'):
                ret_date = self._format_date(params['return_date'])
                self.driver.execute_script(f"document.getElementById('flightReturn').value = '{ret_date}';")
            
            # Wait for overlay
            WebDriverWait(self.driver, 10).until(
                EC.invisibility_of_element_located((By.ID, "overlay1"))
            )
            
            # Set passengers
            self._set_passengers(params.get('passengers', {}))
            
        except Exception as e:
            self.logger.error(f"Error filling form: {e}")
            raise
    
    def _format_date(self, date_str):
        """Convert to dd/MM/yyyy format"""
        from datetime import datetime
        try:
            date_obj = datetime.strptime(date_str, '%d %b %Y')
            return date_obj.strftime('%d/%m/%Y')
        except:
            return date_str
    
    def _set_passengers(self, passengers):
        """Set passenger counts"""
        try:
            # Click passenger field
            pax_input = self.driver.find_element(By.ID, "flightForm_passengers")
            pax_input.click()
            self.random_wait()
            
            # Set adults
            adults = passengers.get('adults', 1)
            for _ in range(adults - 1):
                plus_btn = self.driver.find_element(By.CSS_SELECTOR, ".passPop_plus[aria-controls='passAdults']")
                plus_btn.click()
                self.random_wait(0.5, 1)
            
            # Set children
            children = passengers.get('children', 0)
            for _ in range(children):
                plus_btn = self.driver.find_element(By.CSS_SELECTOR, ".passPop_plus[aria-controls='passChildren']")
                plus_btn.click()
                self.random_wait(0.5, 1)
            
            # Set infants
            infants = passengers.get('infants', 0)
            for _ in range(infants):
                plus_btn = self.driver.find_element(By.CSS_SELECTOR, ".passPop_plus[aria-controls='passInfants']")
                plus_btn.click()
                self.random_wait(0.5, 1)
                
        except Exception as e:
            self.logger.error(f"Error setting passengers: {e}")
    
    def _submit_search(self):
        """Submit search"""
        try:
            search_btn = self.driver.find_element(By.CSS_SELECTOR, "#avl input[type='submit']")
            search_btn.click()
            
            # Wait for results
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.CLASS_NAME, "flightItem"))
            )
            self.random_wait(2, 3)
            
        except Exception as e:
            self.logger.error(f"Error submitting search: {e}")
            raise
    
    def _extract_results(self, params):
        """Extract REAL flight results"""
        results = {}
        
        try:
            # Extract departure flights
            dep_flights = self._extract_flights("outboundFlightListContainer")
            if dep_flights:
                results['departure'] = dep_flights
            
            # Extract return flights
            if params.get('trip_type') == 'round-trip':
                try:
                    ret_flights = self._extract_flights("inboundFlightListContainer")
                    if ret_flights:
                        results['return'] = ret_flights
                except:
                    pass
            
            return results if results else None
            
        except Exception as e:
            self.logger.error(f"Error extracting results: {e}")
            return None
    
    def _extract_flights(self, container_id):
        """Extract flights from container"""
        flights = []
        
        try:
            container = self.driver.find_element(By.ID, container_id)
            flight_items = container.find_elements(By.CLASS_NAME, "flightItemNew")
            
            for item in flight_items:
                flight = self._parse_flight_item(item)
                if flight:
                    flights.append(flight)
                    
        except Exception as e:
            self.logger.error(f"Error extracting flights: {e}")
        
        return flights
    
    def _parse_flight_item(self, item):
        """Parse individual flight item"""
        try:
            html = item.get_attribute('outerHTML')
            soup = BeautifulSoup(html, 'html.parser')
            
            # Get flight number
            title_right = soup.select_one('.flightItem_titleRight strong')
            flight_number = title_right.text.strip() if title_right else None
            
            if not flight_number:
                return None
            
            # Get departure info
            dep_block = soup.select('.flightItem_titleLeft .flightItem_titleTime')
            if len(dep_block) < 2:
                return None
            
            # Departure
            dep_time = dep_block[0].select_one('strong')
            dep_info = dep_block[0].select_one('span')
            
            # Arrival
            arr_time = dep_block[1].select_one('strong')
            arr_info = dep_block[1].select_one('span')
            
            # Parse departure
            dep_city = None
            dep_date = None
            if dep_info:
                info_parts = dep_info.text.strip().split('|')
                if len(info_parts) == 2:
                    dep_date = info_parts[0].strip()
                    dep_city = info_parts[1].strip()
            
            # Parse arrival
            arr_city = None
            arr_date = None
            if arr_info:
                info_parts = arr_info.text.strip().split('|')
                if len(info_parts) == 2:
                    arr_date = info_parts[0].strip()
                    arr_city = info_parts[1].strip()
            
            # Check availability and price
            status_block = soup.select_one('.flightBlockSelect')
            price = None
            if status_block and 'SOLD OUT' not in status_block.text:
                price_elem = soup.select_one('.minPrice')
                if price_elem:
                    price = price_elem.text.strip()
            
            return {
                'flight_number': flight_number,
                'departure': {
                    'time': dep_time.text.strip() if dep_time else None,
                    'city': dep_city,
                    'date': dep_date,
                },
                'arrival': {
                    'time': arr_time.text.strip() if arr_time else None,
                    'city': arr_city,
                    'date': arr_date,
                },
                'price': price,
                'fares': []  # Overland might not have multiple fare types
            }
            
        except Exception as e:
            self.logger.warning(f"Error parsing flight: {e}")
            return None