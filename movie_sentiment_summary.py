import os
import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from wordcloud import WordCloud
import matplotlib.pyplot as plt

# Download VADER lexicon if not already downloaded
try:
    sid = SentimentIntensityAnalyzer()
except LookupError:
    nltk.download('vader_lexicon')
    sid = SentimentIntensityAnalyzer()


def analyze_sentiment(review):
    """
    Analyzes the sentiment of a given review using VADER.
    Returns:
        str: Sentiment category ('positive', 'negative', or 'neutral').
    """
    scores = sid.polarity_scores(review)
    compound_score = scores['compound']

    if compound_score >= 0.05:
        return 'positive'
    elif compound_score <= -0.05:
        return 'negative'
    else:
        return 'neutral'


def get_sentiment_distribution(movie_title):
    """
    Retrieves the sentiment distribution for a given movie from the summary CSV.
    Returns:
        pd.DataFrame: DataFrame containing sentiment counts for the movie.
    """
    summary_df = pd.read_csv("250films/movie_sentiment_summary.csv")
    movie_data = summary_df[summary_df['film_title'] == movie_title]

    if not movie_data.empty:
        sentiment_data = pd.DataFrame({
            'sentiment': ['positive', 'negative', 'neutral'],
            'count': [movie_data['positive_count'].iloc[0],
                      movie_data['negative_count'].iloc[0],
                      movie_data['neutral_count'].iloc[0]]
        })
        return sentiment_data
    else:
        return pd.DataFrame({'sentiment': [], 'count': []})


def get_movie_info(movie_title):
    """
    Retrieves movie information (rating, director, actors) from the movie CSV.
    Returns:
        dict: Dictionary containing movie information.
    """
    try:
        movie_df = pd.read_csv("250films/250 movie.csv")
        movie_data = movie_df[movie_df['Movie_title'] == movie_title]

        if not movie_data.empty:
            movie_info = {
                'rating': movie_data['IMDB Rating'].iloc[0],
                'director': movie_data['Director'].iloc[0],
                'actors': movie_data['Actors'].iloc[0].split(', ')
            }
            return movie_info
        else:
            return {'rating': None, 'director': None, 'actors': []}
    except Exception as e:
        print(f"Error reading movie info: {e}")
        return {'rating': None, 'director': None, 'actors': []}


def generate_wordcloud(movie_title):
    """
    Generates a word cloud image from the reviews of a given movie.
    Returns:
        matplotlib.pyplot: Word cloud image.
    """
    try:
        reviews_directory = "250films/reviews"
        filename = f"{movie_title}.csv"
        filepath = os.path.join(reviews_directory, filename)
        try:
            df = pd.read_csv(filepath)
            if 'Review_body' not in df.columns:
                print(f"Review_body column not found in {filename}")
                return None
            df['Review_body'] = df['Review_body'].astype(str)
            text = ' '.join(df['Review_body'])

            wordcloud = WordCloud(
                width=800,
                height=400,
                background_color='white').generate(text)
            plt.figure(figsize=(8, 4))
            plt.imshow(wordcloud, interpolation='bilinear')
            plt.axis('off')
            return wordcloud.to_array()  # Return the word cloud image as an array
        except Exception as e:
            print(f"Error generating wordcloud: {e}")
            return None
    except FileNotFoundError:
        print(f"Reviews file not found for {movie_title}")
        return None
    except Exception as e:
        print(f"Error generating wordcloud: {e}")
        return None


def compare_movie_ratings(movie_titles):
    """
    Compares the ratings of a list of movies.
    Returns:
        pd.DataFrame: DataFrame containing movie titles and their ratings.
    """
    try:
        movie_df = pd.read_csv("250films/250 movie.csv")
        movie_data = movie_df[movie_df['Movie_title'].isin(movie_titles)]
        if movie_data.empty:
            print(f"No movie info found for {movie_titles}")
            return None
        rating_comparison_data = pd.DataFrame({
            'movie': movie_data['Movie_title'],
            'rating': movie_data['IMDB Rating']
        })
        return rating_comparison_data
    except Exception as e:
        print(f"Error comparing movie ratings: {e}")
        return None


def compare_comment_counts(movie_titles):
    """
    Compares the comment counts of a list of movies.
    Returns:
        pd.DataFrame: DataFrame containing movie titles and their comment counts.
    """
    try:
        summary_df = pd.read_csv("250films/movie_sentiment_summary.csv")
        movie_data = summary_df[summary_df['film_title'].isin(movie_titles)]
        if movie_data.empty:
            print(f"No movie info found for {movie_titles}")
            return None
        comment_count_data = pd.DataFrame({
            'movie': movie_data['film_title'],
            'comment_count': movie_data['positive_count'] + movie_data['negative_count'] + movie_data['neutral_count']
        })
        return comment_count_data
    except Exception as e:
        print(f"Error comparing comment counts: {e}")
        return None


def create_sentiment_summary():
    """
    Analyzes the sentiment of reviews for each movie and creates a summary CSV file.
    """
    reviews_directory = "250films/reviews"
    summary_data = []

    for filename in os.listdir(reviews_directory):
        if filename.endswith(".csv"):
            try:
                filepath = os.path.join(reviews_directory, filename)
                df = pd.read_csv(filepath)
                # Get movie name
                movie_name = df['Movie_name'].iloc[0] if not df.empty else filename[:-4]
                if df.empty:
                    print(f"No reviews found for {filename}")
                    continue
                df['Review_body'] = df['Review_body'].astype(str)
                df['sentiment'] = df['Review_body'].apply(analyze_sentiment)

                sentiment_counts = df['sentiment'].value_counts()
                total_reviews = len(df)

                positive_count = sentiment_counts.get('positive', 0)
                negative_count = sentiment_counts.get('negative', 0)
                neutral_count = sentiment_counts.get('neutral', 0)

                positive_percentage = (
                    positive_count / total_reviews) * 100 if total_reviews else 0
                negative_percentage = (
                    negative_count / total_reviews) * 100 if total_reviews else 0
                neutral_percentage = (
                    neutral_count / total_reviews) * 100 if total_reviews else 0

                summary_data.append({
                    'film_title': movie_name,
                    'positive_count': positive_count,
                    'negative_count': negative_count,
                    'neutral_count': neutral_count,
                    'positive_percentage': positive_percentage,
                    'negative_percentage': negative_percentage,
                    'neutral_percentage': neutral_percentage
                })

                print(f"Processed {filename}")

            except Exception as e:
                print(f"Error processing {filename}: {e}")

    # Create a Pandas DataFrame from the summary data
    summary_df = pd.DataFrame(summary_data)

    # Save the summary DataFrame to a CSV file
    output_path = "movie_sentiment_summary.csv"
    try:
        summary_df.to_csv(output_path, index=False)
        print(f"Successfully created {output_path}")
    except Exception as e:
        print(f"Error creating {output_path}: {e}")


if __name__ == "__main__":
    create_sentiment_summary()
