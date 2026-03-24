# 用户模型
from ..extensions import db


class User(db.Model):
    __tablename__ = 'usr'

    id = db.Column(db.Integer, primary_key=True)
    usr = db.Column(db.String)
    pwd = db.Column(db.String)
    def __repr__(self):
        return f'<User {self.username}>'