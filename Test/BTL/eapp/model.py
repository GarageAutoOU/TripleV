from eapp import db, app
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, Float, Enum
from enum import Enum as RoleEnum


class BaseModel(db.Model):
    # Khong muon tao bang BaseModel ma chi muon ke thua thi them abstract
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class UserRoleEnum(RoleEnum):
    ADMIN = 1
    USER = 2


class User(BaseModel, UserMixin):
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    avatar= db.Column(String(100), default="https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg")
    user_role = db.Column(db.String(20), default=UserRoleEnum.USER)

    def __str__(self):
        return self.name



if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        import hashlib

        u = User(name='admin', username='admin',
                 password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
                 user_role = UserRoleEnum.ADMIN)

        db.session.add(u)
        db.session.commit()
        print("Tao database thanh cong")