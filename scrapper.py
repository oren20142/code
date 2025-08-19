# -*- coding: utf-8 -*-

from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
# from selenium.webdriver.firefox.firefox_profile import FirefoxProfile # Optional
from webdriver_manager.firefox import GeckoDriverManager
from selenium.webdriver.common.by import By

import random
# import json
import time


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/119.0",
]

# OPTIONAL: Update with your actual Firefox profile path
# profile_path = "/home/user/.mozilla/firefox/23fvqanc.default-release-2"

options = Options()
# options.profile = FirefoxProfile(profile_path) # OPTIONAL
# options.add_argument("--headless")  # Run in background (no GUI)
options.set_preference("dom.webdriver.enabled", False)
options.set_preference("useAutomationExtension", False)
options.set_preference("general.useragent.override", random.choice(USER_AGENTS))

service = Service(GeckoDriverManager().install())
driver = webdriver.Firefox(service=service, options=options)


# base_url = "https://www.redfin.com/neighborhood/547223/CA/Los-Angeles/Hollywood-Hills"
# base_url = "https://www.avito.ru/moskva/kvartiry/prodam-ASgBAgICAUSSA8YQ?context=H4sIAAAAAAAA_wEjANz_YToxOntzOjg6ImZyb21QYWdlIjtzOjc6ImNhdGFsb2ciO312FITcIwAAAA&f=ASgBAgICAkSSA8YQsLMUgKKPAw&q=%D0%BC%D0%BE%D1%81%D0%BA%D0%B2%D0%B0+%D0%BA%D0%B2%D0%B0%D1%80%D1%82%D0%B8%D1%80%D1%8B+%D0%BE%D0%B1%D1%8B%D0%B4%D0%B5%D0%BD%D1%81%D0%BA%D0%B8%D0%B9"
base_url =  "https://zeleziaka.ru/cgi-bin/ctl.cgi?area=catalog&cat_id=56"
driver.get(base_url)
time.sleep(random.uniform(5, 8))  # Random delay

# Check if we are being blocked
print(f"Page title: {driver.title}")
if "Access" in driver.title or "blocked" in driver.page_source.lower():
    print("WARNING: Redfin has blocked the request!")
    driver.quit()
    exit()
    

scraped_data = []
page_number = 1

while True:
    print(f"Scraping page {page_number}...")

    # Locate the main listings container

    
    try:
        container = driver.find_element(By.XPATH, "/html/body/div/div[3]/table/tbody")
        # container = driver.find_element(By.ID, "bx_serp-item-list")

        listings = container.find_elements(By.XPATH, "/html/body/div/div[3]/table/tbody/tr")   
        
        # container = driver.find_element("css selector", "div.HomeCardsContainer")
        # listings = container.find_elements("css selector", "div.HomeCardContainer")
    except:
        print("Failed to locate the property list container. Exiting...")
        break

    print(f"Found {len(listings)} listings on page {page_number}")

    for listing in listings:
        # Extract price
        print ('--------------------')        

        element_items = listing.find_elements(By.CLASS_NAME, "itemlist")
        
        name,price      = element_items[0].text.strip().split('\n')
        code,sklad      = element_items[1].text.strip().split('\n')        
        
        # print(name)    
        # print(price)
        # print(code)    
        # print(sklad)
        
        # Store the data
        scraped_data.append({
            "Name_Item": name,
            "Price": price,
            "Code": code,
            "Sklad": sklad
        })            
 

    # Pagination: Check if a "Next Page" button exists
    try:
        next_button = driver.find_element(By.XPATH, '//*[@title="перейти на следующую страницу"]')
        next_button.click()
        page_number += 1
        time.sleep(random.uniform(5, 10))  # Random delay before next request
    except:
        print("No more pages. Scraping complete.")
        break  # Exit loop when no next page exists
        
import pandas as pd
df = pd.DataFrame(scraped_data)
df.to_csv("./data/zelez_price_mainboard.csv", index=False, sep=';')
print(f"{len(df)} listings saved!")

driver.quit()