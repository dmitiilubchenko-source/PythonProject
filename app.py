import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
import hashlib
from extensions import db
from db import init_db
from models import User
from auth import register_user, login_user as auth_login_user
import json
from models import User, Book, Review


load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)
 
secret_key = os.getenv("SECRET_KEY")
db_url = os.getenv("DATABASE_URL")

app = Flask(__name__)
app.url_map.strict_slashes = False

app.config["SECRET_KEY"] = secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
init_db(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route("/")
def index():
    return render_template("index.html",user=current_user if current_user.is_authenticated else None)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user_name = request.form.get("user_name")
        password = request.form.get("password")
        ok, msg = register_user(user_name, password)
        if not ok:
            return render_template("register.html", error=msg)

        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_name = request.form.get("user_name")
        password = request.form.get("password")

        ok, msg = auth_login_user(user_name, password)
        if not ok:
            return render_template("login.html", error=msg)

        user = User.query.filter_by(user_name=user_name).first()
        if not user:
            return render_template("login.html", error="Пользователь не найден в базе")

        login_user(user)

        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))

@app.route("/db_users")
@login_required
def db_users():
    users = User.query.all()
    return jsonify([{"id": u.id, "user_name": u.user_name} for u in users])

@app.route("/api/hash/<string:text>")
def api_hash(text):
    result = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return jsonify({"request": text, "result": result})

@app.route("/about")
def about():
    path = os.path.join(os.path.dirname(__file__), "about.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return render_template("about.html", about=data)

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500

@app.route("/books")
def books():
    items = Book.query.all()
    return render_template("books.html", books=items, user=current_user if current_user.is_authenticated else None)

@app.route("/books/add", methods=["GET", "POST"])
@login_required
def add_book():
    if request.method == "POST":
        title = request.form.get("title")
        author = request.form.get("author")

        if not title or not author:
            return render_template("add_book.html", error="Заполни название и автора")

        book = Book(title=title, author=author)
        db.session.add(book)
        db.session.commit()

        return redirect(url_for("books"))

    return render_template("add_book.html")

@app.route("/books/<int:book_id>", methods=["GET", "POST"])
def book_page(book_id):
    book = Book.query.get_or_404(book_id)

    if request.method == "POST":
        if not current_user.is_authenticated:
            return redirect(url_for("login"))

        rating = request.form.get("rating")
        text = request.form.get("text")

        if not rating or not text:
            reviews = Review.query.filter_by(book_id=book.id).all()
            return render_template("book.html", book=book, reviews=reviews, error="Заполни оценку и отзыв")

        review = Review(user_id=current_user.id, book_id=book.id, rating=int(rating), text=text)
        db.session.add(review)
        db.session.commit()
        return redirect(url_for("book_page", book_id=book.id))

    reviews = Review.query.filter_by(book_id=book.id).all()
    return render_template("book.html", book=book, reviews=reviews, user=current_user if current_user.is_authenticated else None)



if __name__ == "__main__":
    app.run(debug=True)
