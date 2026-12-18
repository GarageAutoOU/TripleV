
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)

app.secret_key = "gara_secret_key_123"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:Viet2006%40@localhost:3306/vvvdb?charset=utf8mb4"
# True: bật chức năng theo dõi thay đổi đối tượng của Flask-SQLAlchemy.
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app)
login = LoginManager(app=app)
login.login_view = 'login_view'
