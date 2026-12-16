import logging
import time
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from typing import Dict, List
from .engines import BaseAirlineScraper
from twocaptcha import TwoCaptcha
from django.conf import settings

logger = logging.getLogger(__name__)

class VidecomAirlineScraper(BaseAirlineScraper):
    """REAL scraper for Videcom airlines (Max Air, United Nigeria, Rano Air)"""
    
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
            self.random_wait(2, 3)
            
            # Wait for form
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "Origin"))
            )
            
            # Fill form
            self._fill_form(search_params)
            
            # Submit and handle CAPTCHA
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
    
    def _fill_form(self, params):
        """Fill Videcom search form"""
        try:
            # Set trip type
            if params.get('trip_type') == 'one-way':
                one_way = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.ID, "ReturnTrip2"))
                )
                one_way.click()
                self.random_wait()
            
            # Get airport codes
            dep_code = self.extract_airport_code(params['from'])
            arr_code = self.extract_airport_code(params['to'])
            
            # Select origin
            origin_select = Select(self.driver.find_element(By.ID, "Origin"))
            for option in origin_select.options:
                if dep_code in option.text:
                    origin_select.select_by_value(option.get_attribute("value"))
                    self.logger.info(f"Selected origin: {option.text}")
                    break
            self.random_wait()
            
            # Select destination
            dest_select = Select(self.driver.find_element(By.ID, "Destination"))
            for option in dest_select.options:
                if arr_code in option.text:
                    dest_select.select_by_value(option.get_attribute("value"))
                    self.logger.info(f"Selected destination: {option.text}")
                    break
            self.random_wait()
            
            # Format dates
            dep_date = params['departure_date'].replace(' ', '-')
            self.driver.execute_script(f"document.getElementById('departuredate').value = '{dep_date}';")
            
            if params.get('trip_type') == 'round-trip' and params.get('return_date'):
                ret_date = params['return_date'].replace(' ', '-')
                self.driver.execute_script(f"document.getElementById('returndate').value = '{ret_date}';")
            
            # Set passengers
            passengers = params.get('passengers', {})
            adult_select = Select(self.driver.find_element(By.ID, "NumberOfAdults"))
            adult_select.select_by_value(str(passengers.get('adults', 1)))
            
            child_select = Select(self.driver.find_element(By.ID, "NumberOfChildren"))
            child_select.select_by_value(str(passengers.get('children', 0)))
            
            infant_select = Select(self.driver.find_element(By.ID, "NumberOfInfants"))
            infant_select.select_by_value(str(passengers.get('infants', 0)))
            
        except Exception as e:
            self.logger.error(f"Error filling form: {e}")
            raise
    
    def _submit_search(self):
        """Submit search and handle CAPTCHA"""
        try:
            # Click search button
            search_btn = self.driver.find_element(By.ID, "submitButton")
            search_btn.click()
            
            # Check for reCAPTCHA
            try:
                WebDriverWait(self.driver, 3).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "g-recaptcha"))
                )
                self.logger.info("reCAPTCHA detected, attempting to solve...")
                
                # Solve reCAPTCHA
                recaptcha = self.driver.find_element(By.CLASS_NAME, "g-recaptcha")
                sitekey = recaptcha.get_attribute("data-sitekey")
                
                solver = TwoCaptcha(settings.SCRAPER_SETTINGS.get('CAPTCHA_API_KEY'))
                result = solver.recaptcha(sitekey=sitekey, url=self.driver.current_url)
                
                if result and 'code' in result:
                    token = result['code']
                    self.driver.execute_script(f"""
                        document.getElementById('g-recaptcha-response').innerHTML = '{token}';
                        ___grecaptcha_cfg.clients[0].callback('{token}');
                    """)
                    self.random_wait(2, 3)
                    
            except:
                # No CAPTCHA
                pass
            
            # Wait for results
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.ID, "calView_0"))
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
            dep_flights = self._extract_flights_table("calView_0")
            if dep_flights:
                results['departure'] = dep_flights
            
            # Extract return flights
            if params.get('trip_type') == 'round-trip':
                try:
                    ret_flights = self._extract_flights_table("calView_1")
                    if ret_flights:
                        results['return'] = ret_flights
                except:
                    pass
            
            return results if results else None
            
        except Exception as e:
            self.logger.error(f"Error extracting results: {e}")
            return None
    
    def _extract_flights_table(self, table_id):
        """Extract REAL flights from Videcom table"""
        flights = []
        
        try:
            table = self.driver.find_element(By.ID, table_id)
            soup = BeautifulSoup(table.get_attribute('outerHTML'), 'html.parser')
            
            # Find flight panels
            flight_panels = soup.select('.flt-panel')
            
            for panel in flight_panels:
                flight = self._parse_flight_panel(panel)
                if flight:
                    flights.append(flight)
                    
        except Exception as e:
            self.logger.error(f"Error extracting table {table_id}: {e}")
        
        return flights
    
    def _parse_flight_panel(self, panel):
        """Parse REAL flight from panel"""
        try:
            # Get flight number
            flight_no = panel.select_one('.flightnumber')
            if not flight_no:
                return None
            
            # Get departure info
            dep_time = panel.select_one('.cal-Depart-time .time')
            dep_city = panel.select_one('.cal-Depart-time .city')
            dep_date = panel.select_one('.cal-Depart-time .flightDate')
            
            # Get arrival info
            arr_time = panel.select_one('.cal-Arrive-time .time')
            arr_city = panel.select_one('.cal-Arrive-time .city')
            arr_date = panel.select_one('.cal-Arrive-time .flightDate')
            
            # Extract fares
            fares = []
            for i in range(1, 5):
                fare_panel = panel.select_one(f'.classband-panel-{i}')
                if fare_panel:
                    price = fare_panel.select_one('.FareClass-price')
                    if price:
                        fares.append({
                            'type': fare_panel.get('data-classband', f'Class {i}'),
                            'price': price.text.strip()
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