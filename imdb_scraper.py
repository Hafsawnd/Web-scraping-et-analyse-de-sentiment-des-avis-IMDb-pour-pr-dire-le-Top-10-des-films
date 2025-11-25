import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import requests
from bs4 import BeautifulSoup
import re
import time
from imdb import IMDb
import os
from config import API_KEYS, CONFIG

def get_imdb_url(movies):
    ia = IMDb(api_key=API_KEYS['imdb'])  # Utilisation de la clé API
    movie_ids = []
    movie_years = []
    movie_titles = []
    imdb_urls = []
    
    for index in range(0, len(movies)-1):
        movie_id = movies['movie_id'][index]
        movie_year = movies['year'][index]
        movie_title = movies['stripped_title'][index]                
        
        search_results = ia.search_movie(movie_title)

        if not search_results:
            print(f"Movie '{movie_title}' not found on IMDb.")
            continue

        movieid = search_results[0].movieID
        movie = ia.get_movie(movieid)
        movie_url = ia.get_imdbURL(movie)
        
        movie_ids.append(movie_id)
        movie_years.append(movie_year)
        movie_titles.append(movie_title)
        imdb_urls.append(movie_url)

    data = {
        'movie_id': movie_ids, 
        'movie_year': movie_years, 
        'stripped_title': movie_titles,
        'imdb_url': imdb_urls
    }
    
    movies_data = pd.DataFrame(data)
    
    # Create data directory if it doesn't exist
    os.makedirs(CONFIG['data_dir'], exist_ok=True)
    movies_data.to_csv(f"{CONFIG['data_dir']}/moviesurl.csv", index=False)

def get_review(url_df, folder_name):
    # Create reviews directory if it doesn't exist
    os.makedirs(f"{CONFIG['data_dir']}/{folder_name}", exist_ok=True)
    
    # Configure Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    try:
        # Initialize the Chrome driver with webdriver-manager
        driver = webdriver.Chrome(ChromeDriverManager().install(), options=chrome_options)
        driver.set_page_load_timeout(CONFIG['timeout'])
        
        user_review_links = []
        for i in range(len(url_df)):
            review_link = url_df['imdb_url'][i] + 'reviews/?ref_=tt_ql_2'
            user_review_links.append(review_link)

        url_df['review_link'] = user_review_links
        
        for i in range(0, len(url_df['review_link'])): 
            try:
                print(f"Processing movie {i+1}/{len(url_df['review_link'])}")
                print(url_df['review_link'][i])
                
                driver.get(url_df['review_link'][i])
                
                # Wait for the page to load
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "review-container"))
                )

                page = 1
                while page < 50:  
                    try:
                        # Wait for the load more button to be clickable
                        load_more = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.ID, "load-more-trigger"))
                        )
                        load_more.click()
                        page += 1
                        time.sleep(2)
                    except (TimeoutException, NoSuchElementException):
                        print(f"No more reviews to load at page {page}")
                        break

                review = driver.find_elements(By.CLASS_NAME, 'review-container')
                
                title = []
                content = []
                rating = []
                date = []
                user_name = []
                
                if len(review) > 0:
                    for n in range(0, min(CONFIG['max_reviews'], len(review))):
                        try:
                            ftitle = review[n].find_element(By.CLASS_NAME, 'title').text
                            fcontent = review[n].find_element(By.CLASS_NAME, 'content').get_attribute("textContent").strip()
                            frating = review[n].find_element(By.CLASS_NAME, 'rating-other-user-rating').text
                            fdate = review[n].find_element(By.CLASS_NAME, 'review-date').text
                            fname = review[n].find_element(By.CLASS_NAME, 'display-name-link').text

                            title.append(ftitle)
                            content.append(fcontent)
                            rating.append(frating)
                            date.append(fdate)
                            user_name.append(fname)
                        except NoSuchElementException:
                            continue

                data = {
                    'User_name': user_name, 
                    'Review title': title, 
                    'Review Rating': rating,
                    'Review date': date,
                    'Review_body': content
                }
                
                review_df = pd.DataFrame(data=data)
                movie = url_df['stripped_title'][i]
                review_df['Movie_name'] = movie
                mid = url_df['movie_id'][i]
                review_df['movie_id'] = mid
                
                review_df.to_csv(f"{CONFIG['data_dir']}/{folder_name}/{mid}.csv", index=False)
                
            except Exception as e:
                print(f"Error processing movie {i+1}: {str(e)}")
                continue
                
    except Exception as e:
        print(f"Error initializing Chrome driver: {str(e)}")
    finally:
        try:
            driver.quit()
        except:
            pass
        print("Done processing all movies")

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(CONFIG['data_dir'], exist_ok=True)
    os.makedirs(CONFIG['reviews_dir'], exist_ok=True)
    
    # Read the movies data
    col_names = [
        'movie_id', 'movie_title', 'release_date', 'video_release_date',
        'imdb_url', 'unknown', 'action', 'adventure', 'animation',
        'children', 'comedy', 'crime', 'documentary', 'drama',
        'fantasy', 'film_noir', 'horror', 'musical', 'mystery',
        'romance', 'sci_fi', 'thriller', 'war', 'western'
    ]

    try:
        movies = pd.read_csv('u.item', sep='|', header=None, names=col_names, encoding='ISO-8859-1')
        # Fix the regex pattern with raw string
        movies['year'] = movies['movie_title'].str.extract(r'.*\((.*)\).*', expand=False)
        movies['stripped_title'] = movies['movie_title'].str.replace(r'\s*\(\d+\)$', '')

        # Retrieve movie IMDb URLs
        print("Retrieving IMDb URLs...")
        get_imdb_url(movies)
        print("Done retrieving links!")

        # Scrape movie reviews
        print("Starting to scrape reviews...")
        movies_imdb = pd.read_csv(f"{CONFIG['data_dir']}/moviesurl.csv")
        movies_imdb = movies_imdb.drop(movies_imdb.columns[movies_imdb.columns.str.contains('Unnamed', case=False)], axis=1)

        get_review(movies_imdb, 'reviews')
        
    except FileNotFoundError:
        print("Error: Could not find 'u.item' file. Please make sure it exists in the current directory.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")