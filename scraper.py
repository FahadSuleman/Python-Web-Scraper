import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def scrape_page(page_number, retries=3):
    url = BASE_URL.format(page_number)

    for attempt in range(retries):
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
            break
        except requests.exceptions.RequestException as e:
            print(f"Page {page_number} failed (attempt {attempt + 1})")
            time.sleep(2)
    else:
        print(f"Skipping page {page_number}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    products = soup.select(".product_pod")

    data = []

    for product in products:
        name = product.h3.a["title"]
        price = product.select_one(".price_color").text.replace("£", "")
        rating = product.p["class"][1]

        data.append({
            "Name": name,
            "Price": price,
            "Rating": rating
        })

    return data


def main():
    all_products = []

    for page in range(1, 6):
        print(f"Scraping page {page}")
        page_data = scrape_page(page)
        all_products.extend(page_data)
        time.sleep(1)

    df = pd.DataFrame(all_products)
    df.to_excel("output/products.xlsx", index=False)

    print("Scraping completed successfully!")


if __name__ == "__main__":
    main()
    
