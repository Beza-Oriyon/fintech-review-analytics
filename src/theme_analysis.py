import pandas as pd               
from collections import Counter    # To count word occurrences in reviews
import re                          # For cleaning text with patterns (regular expressions = search/replace magic)
from nltk.corpus import stopwords  # List of junk words like "the", "is"
import nltk                        # NLTK library for NLP basics (Natural Language Toolkit)

# Download NLTK data if first time (run once, then comment out)
nltk.download('stopwords')         # Gets the stop words list (small download)

# Load the data from sentiment step
df = pd.read_csv('analyzed_reviews.csv')  

# Simple preprocessing: stop words set (faster lookup)
stop_words = set(stopwords.words('english'))  # English junk words: {'the', 'is', 'a', ...}

# Function to clean one review text
def clean_text(text):
    if pd.isna(text):              # If missing, return empty list
        return []
    text = str(text).lower()       # Make all lowercase: "App Slow" → "app slow"
    text = re.sub(r'[^a-z\s]', '', text)  # Remove non-letters/spaces: "app! slow?" → "app slow"
    words = text.split()           # Split into list: "app slow" → ['app', 'slow']
    words = [w for w in words if w not in stop_words and len(w) > 2]  # Remove junk & short: keep 'app' if not junk, skip 'a'
    return words                   # Return list of clean words

# Empty dict to store keywords per bank
keywords_per_bank = {}

# Loop over each unique bank (CBE, BOA, Dashen)
for bank in df['bank'].unique():  #df['bank'].unique() = ['CBE', 'BOA', 'Dashen']
    # Get only reviews for this bank
    bank_reviews = df[df['bank'] == bank]['review']
    
    # Empty list for all words from this bank's reviews
    all_words = []
    
    # Loop over each review, clean it, add words
    for review in bank_reviews:
        all_words.extend(clean_text(review))  # extend adds list to list
    
    # Count common words
    word_counts = Counter(all_words)  # Counter: {'app': 50, 'slow': 30, ...}
    
    # Get top 20 most common
    top_keywords = word_counts.most_common(20)  # [('app', 50), ('slow', 30), ...]
    
    # Save to dict
    keywords_per_bank[bank] = top_keywords
    
    # Print for you to see
    print(f"\nTop keywords for {bank}:")
    for word, count in top_keywords:
        print(f"{word}: {count}")

# Example themes (you edit based on your top keywords)
themes = {
    'CBE': {
        'User Interface & Experience': ['good', 'best', 'nice', 'like', 'easy', 'ui', 'application'],  # Positive UX
        'Reliability & Updates': ['update', 'new', 'working', 'work', 'please', 'make'],  # Issues with updates/working
        'Account Access Issues': ['pin', 'login', 'password', 'blocked'],  # PIN common, assume login related
        'Banking Services': ['cbe', 'bank', 'banking', 'mobile', 'service'],  # Core services
        'Feature Requests': ['use', 'application']  # General use requests
    },
    'BOA': {
        'User Interface & Experience': ['good', 'best'],  # Some positive
        'Reliability & Updates': ['work', 'worst', 'doesnt', 'working', 'update', 'ever', 'cant', 'fix'],  # Strong negatives on reliability
        'Transaction Performance': ['time', 'money', 'transfer'],  # Time/money issues (slow?)
        'Banking Services': ['bank', 'mobile', 'banking', 'boa'],  # Core
        'Feature Requests': ['please', 'use', 'even']  # Requests to fix/use
    },
    'Dashen': {
        'User Interface & Experience': ['good', 'best', 'like', 'nice', 'easy'],  # Strong positive UX
        'Reliability & Updates': ['update', 'time', 'work', 'please', 'always'],  # Time/always issues
        'Account Access Issues': ['account', 'one'],  # Account common (one-time?)
        'Banking Services': ['bank', 'dashen', 'amole', 'banking', 'mobile'],  # Amole specific
        'Feature Requests': ['use', 'application']  # General
    }
}

# Function to assign theme to one review
def assign_theme(review, bank):
    if pd.isna(review):
        return 'Other'
    review_lower = str(review).lower()
    # Look only at this bank's themes
    if bank in themes:
        for theme, words in themes[bank].items():
            if any(word in review_lower for word in words):  # If any keyword in review
                return theme
    return 'Other'

# Apply to table (add bank for checking)
df['main_theme'] = df.apply(lambda row: assign_theme(row['review'], row['bank']), axis=1)

# Save final CSV
df.to_csv('themed_reviews.csv', index=False)
print("Themes added. Saved to themed_reviews.csv")