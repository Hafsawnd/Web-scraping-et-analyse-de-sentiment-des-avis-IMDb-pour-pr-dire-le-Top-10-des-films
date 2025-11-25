import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences

# Load the top 10 movie titles
top_10_movies = [
    "The Shawshank Redemption",
    "The Godfather",
    "Schindler's List",
    "The Godfather Part II",
    "The Dark Knight",
    "12 Angry Men",
    "The Lord of the Rings: The Return of the King",
    "Pulp Fiction",
    "The Lord of the Rings: The Fellowship of the Ring",
    "Fight Club"
]

# Function to load reviews from a directory
def load_reviews(reviews_dir):
    reviews = []
    movie_titles = []
    for filename in os.listdir(reviews_dir):
        if filename.endswith(".csv"):
            movie_title = filename[:-4]  # Remove ".csv" extension
            try:
                filepath = os.path.join(reviews_dir, filename)
                df = pd.read_csv(filepath, encoding='utf-8')
                # Assuming the review text is in the first column
                review_text = ' '.join(df.iloc[:, 0].astype(str).tolist())  # Concatenate all reviews from the first column
                reviews.append(review_text)
                movie_titles.append(movie_title)
            except Exception as e:
                print(f"Error reading {filename}: {e}")
                continue
    return reviews, movie_titles

# Function to load most frequent words
def load_most_frequent_words(filepath):
    df = pd.read_csv(filepath)
    movie_titles = df['movie_title'].tolist()
    frequent_words = df['most_frequent_words'].tolist()
    return frequent_words, movie_titles

# Load reviews and movie titles
reviews_dir = "reviews"
reviews, review_movie_titles = load_reviews(reviews_dir)

# Load most frequent words and movie titles
frequent_words_file = "movie_most_frequent_words.csv"
frequent_words, freq_movie_titles = load_most_frequent_words(frequent_words_file)

# Create DataFrame for reviews
reviews_df = pd.DataFrame({'Movie_title': review_movie_titles, 'Review': reviews})

# Create DataFrame for frequent words
frequent_words_df = pd.DataFrame({'movie_title': freq_movie_titles, 'Frequent_Words': frequent_words})

# Load movie ratings
ratings_df = pd.read_csv('250 movie.csv', usecols=['Movie_title', 'IMDB Rating'])

# Merge reviews and frequent words DataFrames
merged_df = pd.merge(reviews_df, frequent_words_df, left_on='Movie_title', right_on='movie_title', how='inner')

# Merge with ratings
merged_df = pd.merge(merged_df, ratings_df, on='Movie_title', how='inner')

# Create target variable
merged_df['Is_Top_10'] = merged_df['Movie_title'].apply(lambda x: 1 if x in top_10_movies else 0)

# Combine review and frequent words into a single text feature
merged_df['Text'] = merged_df['Review'].astype(str) + ' ' + merged_df['Frequent_Words'].astype(str)

# TF-IDF Vectorization
tfidf_vectorizer = TfidfVectorizer(max_features=2000)  # You can adjust max_features
tfidf_matrix = tfidf_vectorizer.fit_transform(merged_df['Text']).toarray()

# Calculate the average IMDB rating
average_rating = merged_df['IMDB Rating'].mean()

# Create the "Rating_Difference" feature
merged_df['Rating_Difference'] = merged_df['IMDB Rating'] - average_rating

# Tokenization and Padding
max_len = 200  # Maximum sequence length
tokenizer = Tokenizer(num_words=5000)  # Consider top 5000 words
tokenizer.fit_on_texts(merged_df['Text'])
sequences = tokenizer.texts_to_sequences(merged_df['Text'])
padded_sequences = pad_sequences(sequences, maxlen=max_len)

# Prepare data for LSTM
X = padded_sequences
y = merged_df['Is_Top_10'].values

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Define LSTM Model
embedding_dim = 50
model = Sequential([
    Embedding(input_dim=5000, output_dim=embedding_dim, input_length=max_len),
    LSTM(100),
    Dense(1, activation='sigmoid')  # Binary classification
])

model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# Train LSTM model
model.fit(X_train, y_train, epochs=5, batch_size=32)

# Evaluate the model
loss, accuracy = model.evaluate(X_test, y_test)
print(f"LSTM Accuracy: {accuracy}")

# Rule-based system
best_threshold = 8.9
ratings_df = pd.read_csv('250 movie.csv', usecols=['Movie_title', 'IMDB Rating'])
ratings_df['Is_Top_10'] = ratings_df['Movie_title'].apply(lambda x: 1 if x in top_10_movies else 0)
ratings_df['Predicted_Top_10'] = ratings_df['IMDB Rating'].apply(lambda x: 1 if x >= best_threshold else 0)
accuracy = (ratings_df['Is_Top_10'] == ratings_df['Predicted_Top_10']).mean()

print(f"Rule-Based System Accuracy: {accuracy}")
print(ratings_df[['Movie_title', 'IMDB Rating', 'Is_Top_10', 'Predicted_Top_10']])
