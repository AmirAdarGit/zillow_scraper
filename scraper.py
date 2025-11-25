# scraper.py
"""
Handles communication with Nimble API
"""

import requests
import json
import urllib.parse
from config import NIMBLE_BASE64_TOKEN, NIMBLE_API_URL


class NimbleScraper:
    """Wrapper for Nimble Web API"""
    
    def __init__(self):
        self.api_url = NIMBLE_API_URL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Basic {NIMBLE_BASE64_TOKEN}"
        }
    
    def fetch_page(self, url, render=True):
        """
        Fetch a webpage through Nimble API
        
        Args:
            url (str): Target URL to scrape
            render (bool): Enable JavaScript rendering
            
        Returns:
            dict: Response containing HTML and metadata
        """
        payload = {
            "url": url,
            "render": render,
            "country": "US"
        }
        
        try:
            print(f"Fetching: {url[:100]}...")  # Print first 100 chars
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=60
            )
            
            print(f"Response Status Code: {response.status_code}")
            
            response.raise_for_status()
            
            data = response.json()
            print(json.dumps(data, indent=2)[:2000])
            print(f"API Status: {data.get('status')}")
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f"HTTP Error: {e}")
            print(f"Response text: {response.text[:500]}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"Error fetching page: {e}")
            return None


def build_zillow_url_simple(page=1):
    """
    Use the exact working URL from browser
    This URL already has all filters: zip 61761, $1000-2000, single-family only
    """
    if page == 1:
        return "https://www.zillow.com/homes/for_rent/?searchQueryState=%7B%22isMapVisible%22%3Atrue%2C%22mapBounds%22%3A%7B%22north%22%3A40.588828613107985%2C%22south%22%3A40.48145683704846%2C%22east%22%3A-88.87941409448243%2C%22west%22%3A-89.08025790551758%7D%2C%22filterState%22%3A%7B%22fr%22%3A%7B%22value%22%3Atrue%7D%2C%22fsba%22%3A%7B%22value%22%3Afalse%7D%2C%22fsbo%22%3A%7B%22value%22%3Afalse%7D%2C%22nc%22%3A%7B%22value%22%3Afalse%7D%2C%22cmsn%22%3A%7B%22value%22%3Afalse%7D%2C%22auc%22%3A%7B%22value%22%3Afalse%7D%2C%22fore%22%3A%7B%22value%22%3Afalse%7D%2C%22mp%22%3A%7B%22min%22%3A1000%2C%22max%22%3A2000%7D%2C%22tow%22%3A%7B%22value%22%3Afalse%7D%2C%22mf%22%3A%7B%22value%22%3Afalse%7D%2C%22con%22%3A%7B%22value%22%3Afalse%7D%2C%22land%22%3A%7B%22value%22%3Afalse%7D%2C%22apa%22%3A%7B%22value%22%3Afalse%7D%2C%22manu%22%3A%7B%22value%22%3Afalse%7D%2C%22apco%22%3A%7B%22value%22%3Afalse%7D%2C%22r4re%22%3A%7B%22value%22%3Afalse%7D%7D%2C%22isListVisible%22%3Atrue%2C%22mapZoom%22%3A13%2C%22category%22%3A%22cat1%22%7D"
    else:
        # For page 2+, add pagination to the query
        base = "https://www.zillow.com/bloomington-il-61761/rentals/"
        query_encoded = "%7B%22isMapVisible%22%3Atrue%2C%22mapBounds%22%3A%7B%22north%22%3A40.588828613107985%2C%22south%22%3A40.48145683704846%2C%22east%22%3A-88.87941409448243%2C%22west%22%3A-89.08025790551758%7D%2C%22filterState%22%3A%7B%22fr%22%3A%7B%22value%22%3Atrue%7D%2C%22fsba%22%3A%7B%22value%22%3Afalse%7D%2C%22fsbo%22%3A%7B%22value%22%3Afalse%7D%2C%22nc%22%3A%7B%22value%22%3Afalse%7D%2C%22cmsn%22%3A%7B%22value%22%3Afalse%7D%2C%22auc%22%3A%7B%22value%22%3Afalse%7D%2C%22fore%22%3A%7B%22value%22%3Afalse%7D%2C%22mp%22%3A%7B%22min%22%3A1000%2C%22max%22%3A2000%7D%2C%22tow%22%3A%7B%22value%22%3Afalse%7D%2C%22mf%22%3A%7B%22value%22%3Afalse%7D%2C%22con%22%3A%7B%22value%22%3Afalse%7D%2C%22land%22%3A%7B%22value%22%3Afalse%7D%2C%22apa%22%3A%7B%22value%22%3Afalse%7D%2C%22manu%22%3A%7B%22value%22%3Afalse%7D%2C%22apco%22%3A%7B%22value%22%3Afalse%7D%2C%22r4re%22%3A%7B%22value%22%3Afalse%7D%7D%2C%22isListVisible%22%3Atrue%2C%22mapZoom%22%3A13%2C%22category%22%3A%22cat1%22%2C%22usersSearchTerm%22%3A%2261761%22%2C%22regionSelection%22%3A%5B%7B%22regionId%22%3A85145%2C%22regionType%22%3A7%7D%5D%7D"
        
        # Decode, modify, re-encode
        query_str = urllib.parse.unquote(query_encoded)
        query_obj = json.loads(query_str)
        query_obj["pagination"] = {"currentPage": page}
        
        new_query = json.dumps(query_obj, separators=(',', ':'))
        encoded = urllib.parse.quote(new_query)
        
        return f"{base}?searchQueryState={encoded}"


# Test the scraper
if __name__ == "__main__":
    scraper = NimbleScraper()
    
    # Test with the actual Zillow URL
    print("=== Testing with Zillow (filtered URL) ===")
    zillow_url = build_zillow_url_simple(page=1)
    
    result = scraper.fetch_page(zillow_url, render=True)

    if result:
        html = (
            result.get("html_content") or
            result.get("rendered_html") or
            result.get("browser_html") or
            result.get("html")
        )

        if html:
            print("✅ Successfully fetched Zillow page!")
            print(f"HTML length: {len(html)} characters")

            with open("zillow_page.html", "w", encoding="utf-8") as f:
                f.write(html)
            print("💾 Saved to zillow_page.html")
        else:
            print("❌ Nimble returned no usable HTML")
    else:
        print("❌ Failed to fetch Zillow page")
