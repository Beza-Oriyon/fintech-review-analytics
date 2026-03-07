import pandas as pd

df= pd.read_csv('raw_reviews.csv')

#Select only relevant columns
df = df[['content', 'score', 'at', 'bank', 'source']]
#Rename columns for clarity
df.columns = ['review', 'rating', 'date', 'bank', 'source']

print(f"Original dataset has {len(df)} reviews.")
# Remove duplicates based on 'review'
duplicates = df[df.duplicated(subset = ['review'], keep = False)]
print("Number of duplicate rows (including first occurrence):" , len(df) - len(df.drop_duplicates(subset = 'review')))

print(f"Number of rows involved in exact duplicates: {len(duplicates)}")
print(f"Number of unique duplicated review texts: {duplicates['review'].nunique()}")

df= df.drop_duplicates(subset= ['review'])
print(f"After removing duplicates, dataset has {len(df)} reviews.")

# Drops rows with missing review text
df = df.dropna(subset = ['review'])

#Normalize data to YYYY-MM-DD

df['date']= pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')

print("\nMissing values check:")
print(df.isnull().sum())

df.to_csv('cleaned_reviews.csv', index=False)
print(f"Cleaned data saved. Final rows: {len(df)}")
