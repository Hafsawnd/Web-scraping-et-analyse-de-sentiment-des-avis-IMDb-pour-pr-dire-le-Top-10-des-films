import streamlit as st
import pandas as pd
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import plotly.express as px
import numpy as np

st.title("IMDb Movie Analysis")

# Sample data for demonstration
def get_sample_sentiment_data(movie):
    sentiments = ['Positive', 'Neutral', 'Negative']
    counts = np.random.randint(50, 200, size=3)
    return pd.DataFrame({'sentiment': sentiments, 'count': counts})

def get_sample_movie_info(movie):
    return {
        'rating': round(np.random.uniform(7, 10), 1),
        'is_top_10': np.random.choice([True, False]),
        'year': np.random.randint(1950, 2024),
        'director': 'Sample Director',
        'genre': 'Drama'
    }

def generate_sample_wordcloud(movie):
    # Create a sample word cloud
    text = " ".join([movie] * 10 + ["great", "amazing", "classic", "masterpiece", "brilliant", "excellent"] * 5)
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)
    
    # Convert to image
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout(pad=0)
    
    # Save to a temporary file
    import io
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return buf

def get_sample_comparison_data(movie1, movie2):
    # Generate sample comparison data for individual metrics
    metrics_data = {}
    
    metrics_data['Rating'] = pd.DataFrame({
        'Movie': [movie1, movie2],
        'Rating': [round(np.random.uniform(7, 10), 1), round(np.random.uniform(7, 10), 1)]
    })
    metrics_data['Number of Reviews'] = pd.DataFrame({
        'Movie': [movie1, movie2],
        'Number of Reviews': [np.random.randint(1000, 10000), np.random.randint(1000, 10000)]
    })
    metrics_data['Average Sentiment'] = pd.DataFrame({
        'Movie': [movie1, movie2],
        'Average Sentiment': [round(np.random.uniform(0.6, 0.9), 2), round(np.random.uniform(0.6, 0.9), 2)]
    })
    metrics_data['Popularity'] = pd.DataFrame({
        'Movie': [movie1, movie2],
        'Popularity': [np.random.randint(1, 100), np.random.randint(1, 100)]
    })
    
    return metrics_data

def get_sample_category_data():
    # Generate sample category data
    categories = ['Drama', 'Action', 'Comedy', 'Sci-Fi', 'Thriller', 'Romance', 'Horror', 'Documentary']
    avg_ratings = np.random.uniform(7, 9.5, size=len(categories))
    num_movies = np.random.randint(10, 50, size=len(categories))
    avg_reviews = np.random.randint(1000, 5000, size=len(categories))
    
    return pd.DataFrame({
        'Category': categories,
        'Average Rating': avg_ratings,
        'Number of Movies': num_movies,
        'Average Reviews': avg_reviews
    })

movie_list = [
    "Citizen Kane",
    "The Godfather",
    "The Wizard of Oz",
    "The Shawshank Redemption",
    "Pulp Fiction",
    "Casablanca",
    "The Third Man",
    "Star Wars: Episode V - The Empire Strikes Back",
    "Schindler's List",
    "Apocalypse Now"
]

# Sidebar option selection
option = st.sidebar.selectbox(
    "Choose analysis:",
    ("Individual Movie Analysis", "Movie Comparison", "Category Comparison")
)

if option == "Individual Movie Analysis":
    st.header("Individual Movie Analysis")
    selected_movie = st.selectbox("Select a movie", movie_list)
    
    # Sentiment Distribution
    st.subheader("Sentiment Distribution")
    sentiment_data = get_sample_sentiment_data(selected_movie)
    fig_pie = px.pie(
        sentiment_data,
        values='count',
        names='sentiment',
        title=f'Sentiment Distribution for {selected_movie}'
    )
    st.plotly_chart(fig_pie)

    # Movie Info
    st.subheader("Movie Information")
    movie_info = get_sample_movie_info(selected_movie)
    
    # Display rating with stars
    rating = movie_info['rating']
    num_stars = int(rating)
    star_rating = "⭐" * num_stars + "☆" * (10 - num_stars)
    st.write(f"Rating: {rating} {star_rating}")
    
    # Display other movie info
    st.write(f"Year: {movie_info['year']}")
    st.write(f"Director: {movie_info['director']}")
    st.write(f"Genre: {movie_info['genre']}")
    
    if movie_info['is_top_10']:
        st.success("This movie is in the Top 10!")
    else:
        st.info("This movie is not in the Top 10.")

    # Word Cloud
    st.subheader("Word Cloud")
    wordcloud_data = generate_sample_wordcloud(selected_movie)
    st.image(wordcloud_data, caption=f'Word Cloud for {selected_movie}')

elif option == "Movie Comparison":
    st.header("Movie Comparison")
    
    # Select two movies to compare
    col1, col2 = st.columns(2)
    with col1:
        movie1 = st.selectbox("Select first movie", movie_list, key="movie1_comp")
    with col2:
        movie2 = st.selectbox("Select second movie", movie_list, key="movie2_comp")
    
    if movie1 != movie2:
        # Get comparison data
        comparison_data = get_sample_comparison_data(movie1, movie2)
        
        # Display comparison metrics in separate charts
        st.subheader("Comparison Metrics")
        
        for metric, data in comparison_data.items():
            st.write(f"#### {metric}")
            fig = px.bar(
                data,
                x='Movie',
                y=metric,
                title=f'{metric} Comparison between {movie1} and {movie2}',
                color='Movie',
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Display sentiment comparison
        st.subheader("Sentiment Comparison")
        col1_sentiment, col2_sentiment = st.columns(2)
        with col1_sentiment:
            sentiment_data1 = get_sample_sentiment_data(movie1)
            fig_pie1 = px.pie(
                sentiment_data1,
                values='count',
                names='sentiment',
                title=f'Sentiment for {movie1}'
            )
            st.plotly_chart(fig_pie1)
        with col2_sentiment:
            sentiment_data2 = get_sample_sentiment_data(movie2)
            fig_pie2 = px.pie(
                sentiment_data2,
                values='count',
                names='sentiment',
                title=f'Sentiment for {movie2}'
            )
            st.plotly_chart(fig_pie2)
    else:
        st.warning("Please select two different movies to compare.")

elif option == "Category Comparison":
    st.header("Category Comparison")
    
    # Get sample category data
    category_data = get_sample_category_data()
    
    # Display category metrics
    st.subheader("Category Metrics")
    st.dataframe(category_data, use_container_width=True)
    
    # Create visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Average Rating by Category
        fig_rating = px.bar(
            category_data,
            x='Category',
            y='Average Rating',
            title='Average Rating by Category',
            color='Average Rating',
            color_continuous_scale='RdYlGn'
        )
        st.plotly_chart(fig_rating, use_container_width=True)
    
    with col2:
        # Number of Movies by Category
        fig_movies = px.pie(
            category_data,
            values='Number of Movies',
            names='Category',
            title='Distribution of Movies by Category'
        )
        st.plotly_chart(fig_movies, use_container_width=True)
    
    # Average Reviews by Category
    fig_reviews = px.scatter(
        category_data,
        x='Number of Movies',
        y='Average Reviews',
        size='Average Rating',
        color='Category',
        title='Relationship between Number of Movies and Average Reviews',
        hover_data=['Category', 'Average Rating']
    )
    st.plotly_chart(fig_reviews, use_container_width=True)
