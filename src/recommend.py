import os
import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
import streamlit as st

@st.cache_resource(show_spinner=False)
def load_assets():
    """
    Load data and prepare the recommendation model.
    Cached aggressively to prevent reloading on every button click.
    """
    current_script_path = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_script_path)
    data_dir = os.path.join(project_root, 'data')
    
    movies_path = os.path.join(data_dir, 'movies.csv')
    ratings_path = os.path.join(data_dir, 'ratings.csv')
    
    if not os.path.exists(movies_path) or not os.path.exists(ratings_path):
        return None
        
    try:
        # Load only necessary columns to save RAM
        movies = pd.read_csv(movies_path, usecols=['movieId', 'title', 'genres'])
        ratings = pd.read_csv(ratings_path, usecols=['userId', 'movieId', 'rating'])
        
        movie_col = 'movieId'
        user_col = 'userId'
        
        # Preprocess movies: extract year safely
        movies['year'] = movies['title'].astype(str).str.extract(r'\((\d{4})\)').fillna(1990).astype(int)
        
        # Optimize dtypes for reduced memory footprint
        movies['year'] = movies['year'].astype(np.int16)
        ratings['rating'] = ratings['rating'].astype(np.float32)
        
        # Create pivot table efficiently
        movie_user_matrix = ratings.pivot_table(index=movie_col, columns=user_col, values='rating').fillna(0)
        
        # Fit NearestNeighbors model
        model_knn = NearestNeighbors(metric='cosine', algorithm='brute', n_neighbors=20, n_jobs=-1)
        model_knn.fit(movie_user_matrix.values)
        
        return {
            'movies': movies,
            'ratings': ratings,
            'matrix_index': movie_user_matrix.index,
            'matrix_values': movie_user_matrix.values,
            'model': model_knn,
            'movie_col': movie_col,
            'user_col': user_col
        }
    except Exception as e:
        print(f"Error loading assets: {e}")
        return None

@st.cache_data(show_spinner=False)
def get_recommendations(user_id, top_n=10, _assets=None):
    """
    Generate movie recommendations for a given user using highly optimized vectorized operations.
    _assets prefix prevents Streamlit from hashing the large model/data.
    """
    if _assets is None:
        _assets = load_assets()
        
    if _assets is None:
        return "⚠️ Data files not found or corrupted. Please check the 'data' folder."
        
    movies = _assets['movies']
    ratings = _assets['ratings']
    matrix_index = _assets['matrix_index']
    matrix_values = _assets['matrix_values']
    model = _assets['model']
    movie_col = _assets['movie_col']
    user_col = _assets['user_col']
    
    # Extract user ratings efficiently
    user_ratings = ratings[ratings[user_col] == user_id]
    
    if user_ratings.empty:
        # Fallback: Popular movies
        popular_movie_ids = ratings[movie_col].value_counts().head(top_n).index
        recs = movies[movies[movie_col].isin(popular_movie_ids)].copy()
        recs['predicted_rating'] = 5.0
        return recs[['title', 'genres', 'year', 'predicted_rating']]
    
    # Get top movies liked by this user
    liked_mask = user_ratings['rating'] >= 4.0
    liked_movies = user_ratings[liked_mask][movie_col].values
    
    if len(liked_movies) == 0:
        liked_movies = user_ratings.sort_values(by='rating', ascending=False).head(3)[movie_col].values
        
    seen_movies = set(user_ratings[movie_col].values)
    
    # Filter valid liked movies present in matrix
    # Create mapping from index to integer position for fast lookup
    index_positions = pd.Series(np.arange(len(matrix_index)), index=matrix_index)
    
    # Get positions of valid liked movies
    valid_liked_movies = [m for m in liked_movies if m in index_positions]
    
    if not valid_liked_movies:
        return "🔍 No similar movies found based on your current ratings."
        
    # Get row indices for the model
    row_indices = index_positions[valid_liked_movies].values
    
    # Vectorized K-Neighbors query (one single call for all liked movies)
    # query matrix_values[row_indices]
    distances, indices = model.kneighbors(matrix_values[row_indices], n_neighbors=top_n+1)
    
    # Flatten the 2D arrays (ignoring the first column which is the movie itself)
    sim_movie_indices = indices[:, 1:].flatten()
    sim_distances = distances[:, 1:].flatten()
    
    # Retrieve actual movie IDs and compute scores
    sim_movie_ids = matrix_index[sim_movie_indices]
    scores = 1 - sim_distances
    
    # Build DataFrame
    rec_df = pd.DataFrame({movie_col: sim_movie_ids, 'score': scores})
    
    # Filter out seen movies efficiently using numpy isin
    rec_df = rec_df[~rec_df[movie_col].isin(seen_movies)]
    
    if rec_df.empty:
        return "🔍 No new recommendations found."
        
    # Aggregate duplicate recommendations (take max score) and get Top N
    rec_df = rec_df.groupby(movie_col, as_index=False)['score'].max()
    rec_df = rec_df.nlargest(top_n, 'score')
    
    # Merge with movie details
    result = rec_df.merge(movies, on=movie_col)
    result['predicted_rating'] = (result['score'] * 5.0).clip(1.0, 5.0)
    
    return result[['title', 'genres', 'year', 'predicted_rating']]

if __name__ == "__main__":
    print("Testing Optimized Recommendation Logic...")
    recs = get_recommendations(user_id=1, top_n=5)
    print(recs)
