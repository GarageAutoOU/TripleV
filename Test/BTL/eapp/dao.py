from eapp import app, db
import hashlib
from eapp.model import User
import cloudinary.uploader

def authentication(username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    return User.query.filter(User.username.__eq__(username.strip())  & User.password.__eq__(password)).first()


def get_user_by_id(user_id):
    return User.query.get(user_id)