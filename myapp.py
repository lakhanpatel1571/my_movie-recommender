import pickle
import streamlit as st
import requests

# ------------------ CONFIG ------------------
TMDB_API_KEY = "8265bd1679663a7ea12ac168da84d2e8"
FALLBACK_POSTER = "https://via.placeholder.com/500x750?text=No+Poster"

# ------------------ FETCH POSTER ------------------
@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    """
    Fetch movie poster from TMDB API.
    Returns fallback poster if unavailable or request fails.
    """
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&language=en-US"
        response = requests.get(url, timeout=5)
        if response.status_code != 200:
            return FALLBACK_POSTER
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
        return FALLBACK_POSTER
    except requests.exceptions.RequestException:
        return FALLBACK_POSTER

# ------------------ RECOMMENDATION ------------------
def recommend(movie):
    """
    Given a movie title, return top 5 recommended movie names and posters.
    """
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_posters.append(fetch_poster(movie_id))

    return recommended_movie_names, recommended_movie_posters

# ------------------ STREAMLIT UI ------------------
st.set_page_config(page_title="Movie Recommender", layout="wide")
st.title("🎬 Movie Recommender System")

# Load movies and similarity matrix
movies = pickle.load(open("model/movie_list.pkl", "rb"))
similarity = pickle.load(open("model/similarity.pkl", "rb"))

movie_list = movies["title"].values

# Dropdown to select movie
selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movie_list
)

# Show recommendations
if st.button("Show Recommendation"):
    recommended_names, recommended_posters = recommend(selected_movie)

    # Display in 5 columns
    cols = st.columns(5)
    for i in range(5):
        with cols[i]:
            st.text(recommended_names[i])
            st.image(recommended_posters[i])
