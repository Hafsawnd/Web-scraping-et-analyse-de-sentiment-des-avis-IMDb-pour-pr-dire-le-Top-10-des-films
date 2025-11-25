import pandas as pd
import plotly.express as px

def compare_genres(genre1, genre2):
    """
    Compares two genres based on various metrics.
    Returns:
        plotly.graph_objects.Figure: A Plotly figure containing the comparison.
    """
    try:
        movie_df = pd.read_csv("250 movie.csv")

        # Filter movies by selected genres
        genre1_movies = movie_df[movie_df['Genre'].str.contains(genre1, case=False, na=False)]
        genre2_movies = movie_df[movie_df['Genre'].str.contains(genre2, case=False, na=False)]

        # Calculate the number of movies in each genre
        genre1_count = len(genre1_movies)
        genre2_count = len(genre2_movies)

        # Calculate the average rating for each genre
        genre1_avg_rating = genre1_movies['IMDB Rating'].mean()
        genre2_avg_rating = genre2_movies['IMDB Rating'].mean()

        # Create a DataFrame for the comparison
        comparison_data = pd.DataFrame({
            'Genre': [genre1, genre2],
            'Number of Movies': [genre1_count, genre2_count],
            'Average Rating': [genre1_avg_rating, genre2_avg_rating]
        })

        # Create a bar chart using Plotly Express
        fig = px.bar(comparison_data, x='Genre', y=['Number of Movies', 'Average Rating'],
                     title=f'Comparison of {genre1} and {genre2} Genres')

        return fig

    except Exception as e:
        print(f"Error comparing genres: {e}")
        return None
