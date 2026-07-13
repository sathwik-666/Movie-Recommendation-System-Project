from flask import Flask, render_template, request
import pickle
import requests
import difflib   

movies = pickle.load(open('movies.pkl', 'rb'))
similarity = pickle.load(open('similarity.pkl', 'rb'))

API_KEY = "b7c2031bd13fbad127a26e35d233c257"

def fetch_poster(movie_title):
    url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_title}"
    data = requests.get(url).json()

    if data.get('results'):
        poster_path = data['results'][0].get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path

    return "https://via.placeholder.com/300x450?text=No+Image"

def fetch_trailer(movie_title):
    search_url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_title}"
    data = requests.get(search_url).json()

    if data.get('results'):
        movie_id = data['results'][0]['id']

        video_url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={API_KEY}"
        video_data = requests.get(video_url).json()

        for video in video_data.get('results', []):
            if video['type'] == "Trailer" and video['site'] == "YouTube":
                return f"https://www.youtube.com/embed/{video['key']}"

    return None

def recommend(movie):
    try:
        movie = movie.lower().strip()

        all_titles = movies['title'].tolist()
        match = difflib.get_close_matches(movie, all_titles, n=1, cutoff=0.4)

        if not match:
            return [], [], []

        matched_title = match[0]

        index = movies[movies['title'] == matched_title].index[0]

        distances = list(enumerate(similarity[index]))
        movies_list = sorted(distances, key=lambda x: x[1], reverse=True)[1:6]

        names, posters, trailers = [], [], []

        for i in movies_list:
            title = movies.iloc[i[0]].title
            names.append(title)
            posters.append(fetch_poster(title))
            trailers.append(fetch_trailer(title))

        return names, posters, trailers

    except Exception as e:
        print("ERROR:", e)
        return [], [], []
    
app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/recommend', methods=['POST'])
def recommend_movies():
    movie = request.form['movie']

    names, posters, trailers = recommend(movie)

    if not names:
        return render_template('index.html', error="Movie not found. Please check spelling.")

    return render_template('index.html', names=names, posters=posters, trailers=trailers)
if __name__ == "__main__":
    app.run(debug=True)
