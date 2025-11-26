#!/usr/bin/env python3
"""
Scrape Zillow rentals and save results
"""

from scraper import NimbleScraper, build_zillow_url
from parser import ZillowParser
import pandas as pd
import json
import os

def scrape_zillow():
    """
    Scrape the single Zillow page and return all properties
    """
    scraper = NimbleScraper()
    
    print("=" * 70)
    print("ZILLOW SCRAPER")
    print("=" * 70)
    
    print(f"\n📄 Scraping Zillow rentals...")
    print("-" * 70)
    
    # Build URL
    url = build_zillow_url()
    
    # Fetch the page
    result = scraper.fetch_page(url, render=True)
    
    if not result:
        print("❌ Failed to fetch page")
        return []
    
    # Get HTML content
    html = (
        result.get("html_content") or
        result.get("rendered_html") or
        result.get("browser_html") or
        result.get("html")
    )
    
    if not html:
        print("❌ No HTML content received")
        return []
    
    # Parse the page
    parser = ZillowParser(html)
    properties = parser.parse_all_properties()
    
    if not properties:
        print("⚠️  No properties found")
        return []
    
    print(f"✅ Scraped {len(properties)} properties")
    
    return properties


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
    csv_file = 'output/zillow_rentals.csv'
    df.to_csv(csv_file, index=False)
    print(f"✅ Saved CSV: {csv_file} ({len(properties)} properties)")
    
    # Export to JSON
    json_file = 'output/zillow_rentals.json'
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
    
    stats_file = 'output/summary_stats.json'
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
    # Scrape the single page
    properties = scrape_zillow()
    
    # Save results
    save_results(properties)