import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Load the cleaned reviews
df = pd.read_csv('cleaned_reviews.csv')

print(f"Loaded {len(df)} reviews for sentiment analysis.")

# Initialize VADER sentiment analyzer

analyzer = SentimentIntensityAnalyzer()

# Function to classify sentiment based on compound score

def get_sentiment(text):

    if pd.isna(text) or not isinstance(text, str) or text.strip() == "":
        return 'Neutral'  # Handle empty or non-string reviews as Neutral   

    #Ask vader to analyze the review text and give us a compound score

    scores = analyzer.polarity_scores(text)
    
    #The compound score is a single number that summarizes the overall sentiment of the text. It ranges from -1 (most negative) to +1 (most positive).
    compound = scores['compound']

    # Classify sentiment based on compound score thresholds

    if compound >= 0.05:
        label = 'Positive'
    elif compound <= -0.05:
        label = 'Negative'          
    else:
        label = 'Neutral'   
    return label, compound

    # Apply the sentiment analysis function to each review and create new columns for sentiment label and compound score

df[['sentiment_label', 'sentiment_score']] = df['review'].apply(lambda x: pd.Series(get_sentiment(x)))

df.to_csv('analyzed_reviews.csv', index=False)
print("Done! Saved to analyzed_reviews.csv with sentiment added.")

# Quick look at results (very useful!)
print("\nHow many positive/negative/neutral?")
print(df['sentiment_label'].value_counts())          # Counts each label

print("\nPercentage:")
print(df['sentiment_label'].value_counts(normalize=True) * 100)

print("\nAverage sentiment score by bank (higher = happier):")
print(df.groupby('bank')['sentiment_score'].mean().round(3))

print("\nExample reviews with sentiment:")
print(df[['bank', 'review', 'sentiment_label', 'sentiment_score']].head(10))
