
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary.uploader

app = Flask(__name__)

app.secret_key = "gara_secret_key_123"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:Tuanvy181006%40@localhost:3306/vvvdb?charset=utf8mb4"
# True: bật chức năng theo dõi thay đổi đối tượng của Flask-SQLAlchemy.
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app)
login = LoginManager(app=app)
login.login_view = 'login_view'



cloudinary.config(
    cloud_name='ua6ltwvg',
    # api_key dong ten cua api
    api_key='372758499233512',
    # api_secret dong mat khau cua api
    api_secret='kD5OJS7llb4i3_jd0EOct3LPkDg'
)
