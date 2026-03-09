import psycopg2
import pandas as pd

# Step 1: Connect to default 'postgres' DB
conn = psycopg2.connect(
    dbname="postgres",
    user="postgres",
    password="beza12",  # Change to yours
    host="localhost"
)
conn.autocommit = True
cursor = conn.cursor()

# Step 2: Check if 'bank_reviews' exists
cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'bank_reviews';")
exists = cursor.fetchone() is not None

# Create if not exists
if not exists:
    cursor.execute("CREATE DATABASE bank_reviews;")
    print("Created bank_reviews database.")
else:
    print("bank_reviews database already exists.")

# Close and reconnect to new DB
conn.close()
conn = psycopg2.connect(
    dbname="bank_reviews",
    user="postgres",
    password="beza12",
    host="localhost"
)
cursor = conn.cursor()

# Step 3: Create tables (schema)
cursor.execute("""
CREATE TABLE IF NOT EXISTS banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(50),
    app_name VARCHAR(100)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    review_id SERIAL PRIMARY KEY,
    bank_id INTEGER REFERENCES banks(bank_id),
    review_text TEXT,
    rating INTEGER,
    review_date DATE,
    sentiment_label VARCHAR(10),
    sentiment_score FLOAT,
    source VARCHAR(20),
    main_theme VARCHAR(50)
);
""")
conn.commit()

# Step 4: Load CSV and insert data
df = pd.read_csv('themed_reviews.csv')

# Insert unique banks
unique_banks = df['bank'].unique()
bank_id_map = {}
for bank in unique_banks:
    cursor.execute("""
    INSERT INTO banks (bank_name, app_name)
    VALUES (%s, %s) RETURNING bank_id;
    """, (bank, bank + ' Mobile'))
    bank_id = cursor.fetchone()[0]
    bank_id_map[bank] = bank_id

# Insert reviews
for index, row in df.iterrows():
    cursor.execute("""
    INSERT INTO reviews (bank_id, review_text, rating, review_date, sentiment_label, sentiment_score, source, main_theme)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
    """, (
        bank_id_map[row['bank']],
        row['review'],
        row['rating'],
        row['date'],
        row['sentiment_label'],
        row['sentiment_score'],
        row['source'],
        row['main_theme']
    ))

conn.commit()

# Step 5: Verify
cursor.execute("SELECT COUNT(*) FROM reviews;")
print("Total reviews in DB:", cursor.fetchone()[0])

cursor.execute("SELECT b.bank_name, AVG(r.rating) FROM reviews r JOIN banks b ON r.bank_id = b.bank_id GROUP BY b.bank_name;")
print("Average rating per bank:", cursor.fetchall())

# Close
cursor.close()
conn.close()
print("Done! Data stored in bank_reviews DB.")