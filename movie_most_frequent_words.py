import os
import csv
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import string

def analyze_reviews(reviews_dir):
    """
    Analyzes movie reviews to find the most frequent words for each movie.

    Args:
        reviews_dir (str): The directory containing the review CSV files.

    Returns:
        dict: A dictionary where keys are movie titles and values are lists of the most frequent words.
    """

    movie_word_frequencies = {}

    for filename in os.listdir(reviews_dir):
        if filename.endswith(".csv"):
            movie_title = filename[:-4]  # Remove ".csv" extension
            movie_title = movie_title.replace("'", "'") # Replace ' with apostrophe
            movie_title = movie_title.replace('-', ' ')

            filepath = os.path.join(reviews_dir, filename)
            all_reviews_text = ""

            with open(filepath, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                next(reader, None)  # Skip the header row
                for row in reader:
                    try:
                        review_text = row[0]  # Assuming review text is in the first column
                        all_reviews_text += " " + review_text
                    except IndexError:
                        print(f"IndexError in file {filename}, skipping row")
                        continue

            # Data Cleaning
            all_reviews_text = all_reviews_text.lower()
            all_reviews_text = all_reviews_text.translate(str.maketrans('', '', string.punctuation))

            # Tokenization
            word_tokens = word_tokenize(all_reviews_text)

            # Remove Stop Words
            stop_words = set(stopwords.words('english'))
            filtered_words = [w for w in word_tokens if not w in stop_words]

            # Calculate Word Frequencies
            word_frequency = nltk.FreqDist(filtered_words)

            # Get Most Frequent Words
            most_common_words = [word for word, count in word_frequency.most_common(10)]  # Top 10 words

            movie_word_frequencies[movie_title] = most_common_words

    return movie_word_frequencies


def write_to_csv(movie_word_frequencies, output_filename="movie_most_frequent_words.csv"):
    """
    Writes the movie title and most frequent words to a CSV file.

    Args:
        movie_word_frequencies (dict): A dictionary containing movie titles and their most frequent words.
        output_filename (str): The name of the output CSV file.
    """

    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["movie_title", "most_frequent_words"])  # Write header row

        for movie_title, words in movie_word_frequencies.items():
            writer.writerow([movie_title, ", ".join(words)])


if __name__ == "__main__":
    reviews_directory = "reviews"
    nltk.download('stopwords')
    nltk.download('punkt')
    movie_word_frequencies = analyze_reviews(reviews_directory)
    write_to_csv(movie_word_frequencies)
    print("Most frequent words analysis complete. Results written to movie_most_frequent_words.csv")
