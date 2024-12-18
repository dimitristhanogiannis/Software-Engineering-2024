#Εδω θα μετατρέπουμε τα tables της βάσης σε python objects

from app import db


class User(db.Model):
    __tablename__ = 'users' ## ΑΥΤΗ Η ΓΡΑΜΜΗ ΕΙΝΑΙ ΠΟΛΥ ΣΗΜΑΝΤΙΚΗ
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'