#!/usr/bin/env python3
"""
Scrape ALL pages from Zillow and save combined results
"""

from scraper import NimbleScraper, build_zillow_url_simple
from parser import ZillowParser
import pandas as pd
import json
import time
import os

def scrape_all_pages(max_pages=10):
    """
    Scrape multiple pages and combine results
    
    Args:
        max_pages: Maximum number of pages to scrape (safety limit)
    """
    scraper = NimbleScraper()
    all_properties = []
    
    print("=" * 70)
    print("ZILLOW MULTI-PAGE SCRAPER")
    print("=" * 70)
    
    page = 1
    total_pages = None
    
    while page <= max_pages:
        print(f"\n📄 Scraping Page {page}...")
        print("-" * 70)
        
        # Build URL for this page
        url = build_zillow_url_simple(page=page)
        
        # Fetch the page
        result = scraper.fetch_page(url, render=True)
        
        if not result:
            print(f"❌ Failed to fetch page {page}")
            break
        
        # Get HTML content
        html = (
            result.get("html_content") or
            result.get("rendered_html") or
            result.get("browser_html") or
            result.get("html")
        )
        
        if not html:
            print(f"❌ No HTML content on page {page}")
            break
        
        # Parse the page
        parser = ZillowParser(html)
        properties = parser.parse_all_properties()
        
        if not properties:
            print(f"⚠️  No properties found on page {page}")
            break
        
        # Get pagination info on first page
        if page == 1:
            pagination = parser.get_pagination_info()
            print("--------------------------------")
            print(pagination)
            print("--------------------------------")
            total_pages = pagination.get('total_pages', 1)
            total_results = pagination.get('total_results', 0)
            
            print(f"\n📊 Total Pages: {total_pages}")
            print(f"📊 Total Results: {total_results}")
            
            if total_pages == 1:
                print("\n✅ Only 1 page of results available")
        
        # Add properties to our collection
        all_properties.extend(properties)
        print(f"✅ Scraped {len(properties)} properties from page {page}")
        print(f"📈 Total so far: {len(all_properties)} properties")
        
        # Check if we've reached the last page
        if total_pages and page >= total_pages:
            print(f"\n✅ Reached last page ({total_pages})")
            break
        
        # Move to next page
        page += 1
        
        # Be nice to the API - wait between requests
        if page <= max_pages and (not total_pages or page <= total_pages):
            wait_time = 3
            print(f"⏳ Waiting {wait_time} seconds before next page...")
            time.sleep(wait_time)
    
    return all_properties


def save_results(properties):
    """Save results to multiple formats"""
    if not properties:
        print("\n❌ No properties to save")
        return
    
    print("\n" + "=" * 70)
    print("EXPORTING DATA")
    print("=" * 70)
    
    # Create output directory
    os.makedirs('output', exist_ok=True)
    
    # Export to CSV
    df = pd.DataFrame(properties)
    csv_file = 'output/zillow_rentals_all_pages.csv'
    df.to_csv(csv_file, index=False)
    print(f"✅ Saved CSV: {csv_file} ({len(properties)} properties)")
    
    # Export to JSON
    json_file = 'output/zillow_rentals_all_pages.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(properties, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved JSON: {json_file}")
    
    # Calculate and save statistics
    prices = [p['price_numeric'] for p in properties if p.get('price_numeric')]
    areas = [p['area_sqft'] for p in properties if p.get('area_sqft')]
    
    stats = {
        'total_properties': len(properties),
        'with_images': sum(1 for p in properties if p.get('has_image')),
        'avg_price': sum(prices) / len(prices) if prices else 0,
        'min_price': min(prices) if prices else 0,
        'max_price': max(prices) if prices else 0,
        'avg_area': sum(areas) / len(areas) if areas else 0,
    }
    
    stats_file = 'output/summary_stats_all_pages.json'
    with open(stats_file, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2)
    print(f"✅ Saved Stats: {stats_file}")
    
    print(f"\n🎉 All data exported to 'output/' directory!")
    
    # Display summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Total Properties: {len(properties)}")
    if prices:
        print(f"Price Range: ${min(prices):,.0f} - ${max(prices):,.0f}")
        print(f"Average Price: ${stats['avg_price']:,.0f}")
    if areas:
        print(f"Average Area: {stats['avg_area']:,.0f} sqft")


if __name__ == "__main__":
    # Scrape all pages (max 10 pages for safety)
    all_properties = scrape_all_pages(max_pages=10)
    
    # Save results
    save_results(all_properties)