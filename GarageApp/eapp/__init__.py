from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary.uploader

app = Flask(__name__)

app.secret_key = "gara_secret_key_123"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:root@localhost:3306/garagedb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app)
login = LoginManager(app=app)
login.login_view = 'login_view'
login.login_message=None


cloudinary.config(
    cloud_name='ua6ltwvg',
    api_key='372758499233512',
    api_secret='kD5OJS7llb4i3_jd0EOct3LPkDg'
)
