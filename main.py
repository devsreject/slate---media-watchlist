from flask import Flask, redirect, url_for, render_template, request, jsonify, flash
import omdb
import os
from dotenv import load_dotenv
from models import db, User, Watchlist, Media, MediaWatchlist, Genre
from sqlalchemy import select
from flask_login import LoginManager, login_user, current_user, login_required, logout_user


load_dotenv()

api_key = os.getenv("API_KEY")
omdb.set_default('apikey', api_key)

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
db.init_app(app)

app.secret_key = os.getenv("SECRET_KEY") #for flask-login to work you need this
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route("/registration")
def registration():
    return render_template("registration.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("homepage"))

    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not username:
        flash("Username is required.")
        return render_template("login.html")

    if not password:
        flash("Password is required.")
        return render_template("login.html")

    try:
        user = db.session.scalar(
            select(User).where(User.username == username)
        )
    except Exception:
        flash("An error occurred. Please try again.")
        return render_template("login.html")

    if user is None:
        flash("Username doesn't exist.")
        return render_template("login.html")

    if not user.check_password(password):
        flash("Incorrect password. Try again.")
        return render_template("login.html")

    login_user(user)
    return redirect(url_for("homepage"))
    
    
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("homepage"))

    if request.method == "GET":
        return render_template("signup.html")

    email = request.form.get("email", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not email:
        flash("Email is required.")
        return redirect(url_for("signup"))

    if not username:
        flash("Username is required.")
        return redirect(url_for("signup"))

    if not password:
        flash("Password is required.")
        return redirect(url_for("signup"))

    existing_email = db.session.scalar(
        select(User).where(User.email == email)
    )

    if existing_email:
        flash("Email already exists.")
        return redirect(url_for("signup"))

    existing_username = db.session.scalar(
        select(User).where(User.username == username)
    )

    if existing_username:
        flash("Username already exists.")
        return redirect(url_for("signup"))

    new_user = User(email=email, username=username)
    new_user.set_password(password)

    default_watchlist = Watchlist(
        user=new_user,
        watchlist_name="My Watchlist"
    )

    try:
        db.session.add(new_user)
        db.session.add(default_watchlist)
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("An error occurred while creating your account.")
        return redirect(url_for("signup"))

    flash("Account created successfully.")
    return redirect(url_for("login"))


@app.route("/")
def homepage():
    return render_template("index.html")

@app.route("/search", methods=["GET"])
def search_media():
    title = request.args.get("search_bar")
    page = request.args.get("page", 1, type=int)

    if not title:
        return render_template("index.html")

    search_results = omdb.search(title, page=page)


    if not isinstance(search_results, list):
        return redirect(url_for("search_media", search_bar=title, page=1))

    return render_template("index.html",
        search_results=search_results,
        title=title,
        page=page
    )

@app.route("/search/<title>/<imdb_id>") #only imdb_id is required 
def get_full_details(title, imdb_id): #title only present for semantic purpose
    media_detail = omdb.imdbid(imdb_id, fullplot="full")
    media_detail['poster'] = upgrade_poster_url(media_detail.get('poster'))
    return render_template("detailed_info.html", media_detail=media_detail)

def upgrade_poster_url(url):
    if not url or url == 'N/A':
        return url
    if '_V1_' in url:
        base = url.split('_V1_')[0]
        return base + '_V1_SX1000.jpg'
    return url


@app.route('/api/get_watchlists', methods=["GET"])
@login_required
def get_watchlists():
    imdb_id = request.args.get("imdb_id")

    
    media_stmt = select(Media).where(Media.imdb_id == imdb_id)
    media = db.session.execute(media_stmt).scalar_one_or_none()

    
    stmt = select(Watchlist).where(Watchlist.user_id == current_user.user_id)
    watchlists = db.session.execute(stmt).scalars().all()

    result = []
    for w in watchlists:
        contains_media = False
        if media:  
            entry_stmt = select(MediaWatchlist).where(
                MediaWatchlist.watchlist_id == w.watchlist_id,
                MediaWatchlist.media_id == media.media_id
            )
            entry = db.session.execute(entry_stmt).scalar_one_or_none()
            contains_media = entry is not None

        result.append({
            "watchlist_id": w.watchlist_id,
            "watchlist_name": w.watchlist_name,
            "contains_media": contains_media,
            "media_id": media.media_id if media else None 
        })

    return jsonify(result)


@app.route('/api/save_media', methods=["POST"])
@login_required
def save_media():
    data = request.get_json()
    imdb_id = data.get("imdb_id")
    watchlist_id = data.get("watchlist_id")

   
    media_request = omdb.imdbid(imdb_id, fullplot="full")

    
    stmt = select(Media).where(Media.imdb_id == imdb_id)
    media = db.session.execute(stmt).scalar_one_or_none()

    if not media:
        
        media = Media(
            imdb_id=imdb_id,
            title=media_request["title"],
            poster_url=media_request["poster"],
            release_date=media_request["released"],
            plot=media_request["plot"],
            metascore=media_request["metascore"],
            imdb_rating=media_request["imdb_rating"],
            type=media_request["type"]
        )
        db.session.add(media)
        db.session.flush()  

        
        for genre_name in media_request["genre"].split(", "):
            genre_stmt = select(Genre).where(Genre.genre_name == genre_name)
            genre = db.session.execute(genre_stmt).scalar_one_or_none()
            if not genre:
                genre = Genre(genre_name=genre_name)
                db.session.add(genre)
                db.session.flush()
            media.genres.append(genre)

    
    existing_stmt = select(MediaWatchlist).where(
        MediaWatchlist.media_id == media.media_id,
        MediaWatchlist.watchlist_id == watchlist_id
    )
    already_exists = db.session.execute(existing_stmt).scalar_one_or_none()

    if not already_exists:
        entry = MediaWatchlist(watchlist_id=watchlist_id, media_id=media.media_id)
        db.session.add(entry)

    db.session.commit()
    return "", 204
    
@app.route("/mywatchlist")
@login_required
def watchlists():
    stmt = select(Watchlist).where(Watchlist.user_id == current_user.user_id)
    result = db.session.execute(stmt)
    user_watchlist = result.scalars().all()
    return render_template("watchlist.html", user_watchlist = user_watchlist)



@app.route("/create_watchlist", methods= ["POST"])
@login_required
def create_watchlist():
    data = request.get_json()
    watchlist_name = data.get("watchlist_name")


    stmt = select(Watchlist).where(Watchlist.user_id == current_user.user_id)
    result = db.session.execute(stmt)
    user_watchlist = result.scalars().all()

    if watchlist_name in [w.watchlist_name for w in user_watchlist]:        
        print("watchlist with this name already exists")
        
    else:
        new_watchlist = Watchlist(user = current_user, watchlist_name = watchlist_name) 
        db.session.add(new_watchlist)
        db.session.commit()
    
    return "", 204 

@app.route("/api/remove_watchlist", methods=["DELETE"])
@login_required
def remove_watchlist():
    data = request.get_json()
    watchlist_id = data.get("watchlist_id")

    stmt = select(Watchlist).where(
        Watchlist.watchlist_id == watchlist_id,
        Watchlist.user_id == current_user.user_id  
    )
    watchlist = db.session.execute(stmt).scalar_one_or_none()

    if not watchlist:
        return "", 404

    db.session.delete(watchlist)
    db.session.commit()
    return "", 204


@app.route("/api/remove_media", methods=["DELETE"])
@login_required
def remove_media():
    data = request.get_json()
    watchlist_id = data.get("watchlist_id")
    media_id = data.get("media_id")


    watchlist_stmt = select(Watchlist).where(
        Watchlist.watchlist_id == watchlist_id,
        Watchlist.user_id == current_user.user_id
    )
    watchlist = db.session.execute(watchlist_stmt).scalar_one_or_none()

    if not watchlist:
        return "", 404

    stmt = select(MediaWatchlist).where(
        MediaWatchlist.watchlist_id == watchlist_id,
        MediaWatchlist.media_id == media_id
    )
    entry = db.session.execute(stmt).scalar_one_or_none()

    if not entry:
        return "", 404

    db.session.delete(entry)
    db.session.commit()
    return "", 204


@app.route("/mywatchlist/<int:watchlist_id>/<watchlist_name>", methods=["GET"])
@login_required
def get_watchlist(watchlist_id, watchlist_name):

    watchlist_stmt = select(Watchlist).where(
        Watchlist.watchlist_id == watchlist_id,
        Watchlist.user_id == current_user.user_id
    )
    watchlist = db.session.execute(watchlist_stmt).scalar_one_or_none()

    if not watchlist:
        return "", 404


    stmt = select(Media).join(MediaWatchlist).where(
        MediaWatchlist.watchlist_id == watchlist_id
    )
    media_list = db.session.execute(stmt).scalars().all()

    return render_template("watchlist_detail.html", watchlist=watchlist, media_list=media_list)

@app.route("/logout")
def logout():
    if current_user.is_authenticated:
        logout_user()
        return redirect(url_for("login"))
    else:
        return redirect(url_for("homepage"))




if __name__ == "__main__":
    app.run(debug= True)
