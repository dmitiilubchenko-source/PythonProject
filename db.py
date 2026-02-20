from extensions import db
from models import User, Book, Review


def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()


def get_user_by_name(user_name: str):
    return User.query.filter_by(user_name=user_name).first()


def create_user(user_name: str, password_hash: str):
    user = User(user_name=user_name, password_hash=password_hash)
    db.session.add(user)
    db.session.commit()
    return user


def get_all_users():
    return User.query.all()


def create_book(title: str, author: str):
    book = Book(title=title, author=author)
    db.session.add(book)
    db.session.commit()
    return book


def get_all_books():
    return Book.query.all()


def create_review(user_id: int, book_id: int, rating: int, text: str):
    review = Review(user_id=user_id, book_id=book_id, rating=rating, text=text)
    db.session.add(review)
    db.session.commit()
    return review
