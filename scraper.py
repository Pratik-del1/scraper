import requests
from bs4 import BeautifulSoup
import json
import yaml
from datetime import datetime

# Load configuration
with open('config/scraper_config.yaml', 'r') as file:
    config = yaml.safe_load(file)

def scrape_site(site_name, category):
    base_url = config['sites'][site_name]['base_url']
    category_url = base_url + config['sites'][site_name]['categories'][category]
    
    products = []
    page_number = 1
    
    while True:
        url = f"{category_url}&page={page_number}"
        response = requests.get(url)
        
        if response.status_code != 200:
            break
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Adjust selectors based on Leroy Merlin's actual site structure
        product_listings = soup.find_all('div', class_='product-card')
        
        if not product_listings:
            break
        
        for listing in product_listings:
            try:
                name = listing.find('a', class_='product-name').text.strip()
                price = listing.find('span', class_='price').text.strip()
                product_url = listing.find('a', href=True)['href']
                brand = listing.find('span', class_='brand').text.strip() if listing.find('span', class_='brand') else None
                image_url = listing.find('img', src=True)['src']
                
                products.append({
                    'name': name,
                    'category': category,
                    'price': price,
                    'url': base_url + product_url,
                    'brand': brand,
                    'image_url': image_url,
                    'timestamp': datetime.now().isoformat()
                })
            except AttributeError:
                continue
        
        page_number += 1
    
    return products

def main():
    all_products = []
    
    for site in config['sites']:
        for category in config['sites'][site]['categories']:
            print(f"Scraping {site} - {category}")
            products = scrape_site(site, category)
            all_products.extend(products)
            
    # Save data to JSON
    with open('data/materials.json', 'w') as file:
        json.dump(all_products, file, indent=4)
    
    print("Scraping complete. Data saved to data/materials.json")

if __name__ == "__main__":
    main()