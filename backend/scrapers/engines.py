import logging
import time
import random
from abc import ABC, abstractmethod
from typing import Dict, Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
from twocaptcha import TwoCaptcha
from django.conf import settings
import undetected_chromedriver as uc

logger = logging.getLogger(__name__)

class WebDriverFactory:
    """Factory for creating real WebDriver instances with anti-detection"""
    
    @staticmethod
    def create_driver(headless: bool = True, proxy_config: Dict = None, use_undetected: bool = False):
        """Create a real Chrome WebDriver with anti-detection measures"""
        
        if use_undetected:
            return WebDriverFactory._create_undetected_driver(headless, proxy_config)
        
        options = Options()
        
        # Random user agent
        user_agents = settings.SCRAPER_SETTINGS.get('USER_AGENTS', [])
        user_agent = random.choice(user_agents) if user_agents else UserAgent().random
        options.add_argument(f'--user-agent={user_agent}')
        
        # Essential arguments
        chrome_args = [
            '--no-sandbox',
            '--disable-dev-shm-usage',
            '--disable-gpu',
            '--window-size=1920,1080',
            '--disable-blink-features=AutomationControlled',
            '--disable-extensions',
            '--disable-plugins',
            '--disable-images',
            '--disable-javascript',
            '--lang=en-NG',
            '--ignore-certificate-errors',
        ]
        
        # Add proxy if configured
        if proxy_config:
            proxy = f"http://{proxy_config['username']}:{proxy_config['password']}@{proxy_config['host']}:{proxy_config['port']}"
            options.add_argument(f'--proxy-server={proxy}')
            logger.info(f"Using proxy: {proxy_config['host']}:{proxy_config['port']}")
        
        # Headless mode
        if headless:
            chrome_args.append('--headless=new')
        
        for arg in chrome_args:
            options.add_argument(arg)
        
        # Exclude automation switches
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Create driver
        try:
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            
            # Set timeouts
            driver.set_page_load_timeout(30)
            driver.implicitly_wait(5)
            
            # Execute anti-detection scripts
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                "userAgent": user_agent.replace("Headless", "")
            })
            
            return driver
        except Exception as e:
            logger.error(f"Failed to create WebDriver: {e}")
            raise
    
    @staticmethod
    def _create_undetected_driver(headless: bool, proxy_config: Dict = None):
        """Create undetected Chrome driver for tough sites"""
        options = uc.ChromeOptions()
        
        if proxy_config:
            proxy = f"http://{proxy_config['username']}:{proxy_config['password']}@{proxy_config['host']}:{proxy_config['port']}"
            options.add_argument(f'--proxy-server={proxy}')
        
        if headless:
            options.add_argument('--headless=new')
        
        driver = uc.Chrome(options=options, version_main=120)
        return driver


class CloudflareHandler:
    """REAL Cloudflare Turnstile handler using 2Captcha"""
    
    def __init__(self):
        self.api_key = settings.SCRAPER_SETTINGS.get('CAPTCHA_API_KEY')
        self.solver = TwoCaptcha(self.api_key)
        logger.info(f"CloudflareHandler initialized with API key: {self.api_key[:5]}...")
    
    def handle(self, driver: webdriver.Chrome) -> bool:
        """Detect and solve REAL Cloudflare challenges"""
        try:
            # Check for Cloudflare challenge
            page_source = driver.page_source.lower()
            if "cf-challenge" in page_source or "cloudflare" in page_source:
                logger.warning("⚠️ Cloudflare challenge detected!")
                return self._solve_turnstile(driver)
            return False
        except Exception as e:
            logger.error(f"Error handling Cloudflare: {e}")
            return False
    
    def _solve_turnstile(self, driver: webdriver.Chrome) -> bool:
        """Solve REAL Turnstile challenge using 2Captcha"""
        try:
            # Extract sitekey
            sitekey = None
            
            # Method 1: From iframe
            iframes = driver.find_elements(By.TAG_NAME, "iframe")
            for iframe in iframes:
                src = iframe.get_attribute("src")
                if src and "challenges.cloudflare.com" in src:
                    driver.switch_to.frame(iframe)
                    try:
                        elem = driver.find_element(By.CSS_SELECTOR, "[data-sitekey]")
                        sitekey = elem.get_attribute("data-sitekey")
                        logger.info(f"Found sitekey in iframe: {sitekey}")
                    finally:
                        driver.switch_to.default_content()
                    break
            
            # Method 2: From window object
            if not sitekey:
                sitekey = driver.execute_script("""
                    return window._cf_chl_opt?.chlApiSitekey || 
                           document.querySelector('[name="cf-turnstile-response"]')?.getAttribute('data-sitekey');
                """)
                if sitekey:
                    logger.info(f"Found sitekey in window: {sitekey}")
            
            if not sitekey:
                logger.error("Could not find sitekey")
                return False
            
            # Solve with 2Captcha
            url = driver.current_url
            logger.info(f"Sending to 2Captcha: sitekey={sitekey}")
            
            result = self.solver.turnstile(sitekey=sitekey, url=url)
            
            if result and 'code' in result:
                token = result['code']
                logger.info("Received token from 2Captcha")
                
                # Inject token and submit
                driver.execute_script(f"""
                    let input = document.querySelector('[name="cf-turnstile-response"]');
                    if (!input) {{
                        input = document.createElement('input');
                        input.type = 'hidden';
                        input.name = 'cf-turnstile-response';
                        document.body.appendChild(input);
                    }}
                    input.value = '{token}';
                    
                    let form = input.closest('form');
                    if (form) form.submit();
                """)
                time.sleep(2)
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error solving Turnstile: {e}")
            return False


class BaseAirlineScraper(ABC):
    """Base class for all REAL airline scrapers"""
    
    def __init__(self, airline_config: Dict):
        self.config = airline_config
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.cloudflare_handler = CloudflareHandler()
        self.driver = None
    
    @abstractmethod
    def search(self, search_params: Dict) -> Dict:
        """REAL search implementation - to be overridden"""
        pass
    
    def setup_driver(self):
        """Create REAL WebDriver for this airline"""
        from django.conf import settings
        
        proxy_config = None
        if self.config.get('requires_proxy') and settings.SCRAPER_SETTINGS.get('PROXY_ENABLED'):
            proxies = settings.SCRAPER_SETTINGS.get('PROXY_LIST', [])
            if proxies:
                proxy_config = random.choice(proxies)
                self.logger.info(f"Using proxy for {self.config['name']}")
        
        use_undetected = self.config['key'] in ['airpeace', 'arikair']
        
        return WebDriverFactory.create_driver(
            headless=settings.SCRAPER_SETTINGS.get('HEADLESS', True),
            proxy_config=proxy_config,
            use_undetected=use_undetected
        )
    
    def random_wait(self, min_sec=1, max_sec=3):
        """Random wait to avoid detection"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def extract_airport_code(self, city_string: str) -> str:
        """Extract REAL airport code from 'Lagos (LOS)'"""
        import re
        match = re.search(r'\(([^)]+)\)', city_string)
        return match.group(1).upper() if match else city_string
    
    def extract_city_name(self, city_string: str) -> str:
        """Extract REAL city name"""
        return city_string.split('(')[0].strip()
    
    def cleanup(self):
        """Clean up driver"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None