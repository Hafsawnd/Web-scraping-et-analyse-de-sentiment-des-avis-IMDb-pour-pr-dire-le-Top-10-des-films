import pandas as pd
import os
import re

def extract_movie_id(link):
    """Extracts the IMDb movie ID (e.g., tt0111161) from a URL."""
    match = re.search(r'(tt\d+)', link)
    if match:
        return match.group(1)
    return None

def filter_scraped_urls(input_csv_path, reviews_dir_path, output_csv_path):
    """
    Filters the input CSV to include only URLs for which a scraped review file exists.
    """
    # First, let's count actual CSV files in the reviews directory
    try:
        actual_csv_files = [f for f in os.listdir(reviews_dir_path) if f.endswith('.csv')]
        print(f"Found {len(actual_csv_files)} CSV files in '{reviews_dir_path}'.")
    except FileNotFoundError:
        print(f"Error: Reviews directory not found at {reviews_dir_path}")
        return
    except Exception as e:
        print(f"Error counting files in reviews directory: {e}")
        # Continue if possible, or return depending on severity

    try:
        main_df = pd.read_csv(input_csv_path)
    except FileNotFoundError:
        print(f"Error: Input CSV file not found at {input_csv_path}")
        return

    if 'URL' not in main_df.columns:
        print(f"Error: Input CSV file must contain a column named 'URL'. Found columns: {main_df.columns.tolist()}")
        return

    # Ensure movie_id column exists or create it
    if 'movie_id' not in main_df.columns:
        print("No 'movie_id' column in input CSV, deriving from 'URL'.")
        main_df['movie_id'] = main_df['URL'].apply(extract_movie_id)
        main_df.dropna(subset=['movie_id'], inplace=True) # Remove rows where movie_id couldn't be extracted
    else:
        print("Using existing 'movie_id' column from input CSV.")

    # After movie_id is ensured and NaNs are dropped:
    print(f"Input CSV has {len(main_df)} rows to process after movie_id handling.")
    if 'movie_id' in main_df.columns:
        unique_movie_ids_in_input = main_df['movie_id'].nunique()
        print(f"Number of unique movie_ids in input CSV: {unique_movie_ids_in_input}")
    else:
        print("Could not determine unique movie_ids as 'movie_id' column is missing post-processing.")


    scraped_rows = []
    not_found_count = 0
    for index, row in main_df.iterrows():
        movie_id = row['movie_id']
        
        if pd.isna(movie_id): 
            print(f"Warning: Row {index} has NaN movie_id for URL: {row['URL']}. Skipping.")
            continue
        
        # Ensure movie_id is a string, as filenames are strings
        movie_id_str = str(movie_id).strip()

        expected_review_file = os.path.join(reviews_dir_path, f"{movie_id_str}.csv")
        
        # Verbose debug for the first 10 iterations
        if index < 10:
            path_exists_result = os.path.exists(expected_review_file)
            print(f"DEBUG (row {index}): movie_id='{movie_id_str}', checking='{expected_review_file}', os.path.exists() -> {path_exists_result}")

        if os.path.exists(expected_review_file):
            scraped_rows.append(row)
        else:
            not_found_count += 1
            # Also print if not found for the first few, to ensure this branch is reachable
            if index < 10 : # Or a different number to see more varied cases
                 print(f"DEBUG (row {index}): File NOT found for movie_id='{movie_id_str}', path='{expected_review_file}'")


    print(f"Number of review files NOT found during filtering: {not_found_count}")
    if scraped_rows:
        scraped_df = pd.DataFrame(scraped_rows)
        # Reorder columns to have 'URL' first, then 'movie_id', then others
        cols = ['URL', 'movie_id'] + [col for col in scraped_df.columns if col not in ['URL', 'movie_id']]
        # Ensure all original columns are present, even if some movies didn't have them
        final_cols = []
        for col in cols:
            if col in scraped_df.columns:
                final_cols.append(col)
        scraped_df = scraped_df[final_cols]

        # Drop duplicate rows based on 'movie_id', keeping the first occurrence
        if 'movie_id' in scraped_df.columns:
            original_count = len(scraped_df)
            scraped_df.drop_duplicates(subset=['movie_id'], keep='first', inplace=True)
            deduplicated_count = len(scraped_df)
            if original_count != deduplicated_count:
                print(f"Removed {original_count - deduplicated_count} duplicate entries based on movie_id.")
        
        scraped_df.to_csv(output_csv_path, index=False)
        print(f"Successfully created '{output_csv_path}' with {len(scraped_df)} unique scraped movie URLs.")
    else:
        print("No scraped review files found. Output CSV will be empty or not created.")

if __name__ == "__main__":
    input_file = 'imdb_URLs_modifiedd.csv'
    reviews_directory = 'data/reviews'
    output_file = 'scraped_imdb_urls.csv'
    
    filter_scraped_urls(input_file, reviews_directory, output_file)
