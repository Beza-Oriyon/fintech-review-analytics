# Import necessary libraries
from google_play_scraper import Sort, reviews  # This brings in the scraping tools
import pandas as pd  # For handling data like a spreadsheet
import datetime  # For working with dates
from config import APPS  # Import the app IDs from our config file


# Empty list to store all reviews
all_reviews = []

# Loop through each bank
for bank, app_id in APPS.items():
    print(f"Scraping reviews for {bank}...")  # Prints progress
    
    # Scrape reviews: Get 400+ per bank, sorted by newest, in English (or default lang), from Ethiopia if possible
    result, continuation_token = reviews(
        app_id,                  # The app's unique ID
        lang='en',              # Language of reviews
        country='et',           # Country (Ethiopia)
        sort=Sort.NEWEST,       # Sort by newest first
        count=500,              # Aim for 500 (more than min 400)
        filter_score_with=None  # All ratings (1-5 stars)
    )
    
    # Add bank name and source to each review
    for review in result:
        review['bank'] = bank
        review['source'] = 'Google Play'
        all_reviews.append(review)

# Convert to a Pandas DataFrame 

df = pd.DataFrame(all_reviews)

# Save to CSV
df.to_csv('raw_reviews.csv', index=False)
print("Scraped and saved to raw_reviews.csv. Now run preprocess.py to clean the data.")