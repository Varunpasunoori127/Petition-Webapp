# app/models.py
from flask_login import UserMixin
from datetime import datetime
from app import db  # ✅ Use the shared db instance

# Association table for many-to-many relationship
signatures = db.Table('signatures',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id')),
    db.Column('petition_id', db.Integer, db.ForeignKey('petition.id'))
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), nullable=True)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_blocked = db.Column(db.Boolean, default=False)

    petitions_created = db.relationship('Petition', backref='creator', lazy='dynamic')
    signed_petitions = db.relationship('Petition', secondary=signatures, backref='signatories', lazy='dynamic')

class Petition(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    email = db.Column(db.String(200), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    image_filename = db.Column(db.String(100), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_approved = db.Column(db.Boolean, default=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    petition_id = db.Column(db.Integer, db.ForeignKey('petition.id'), nullable=False)

    user = db.relationship('User', backref='comments')
    petition = db.relationship('Petition', backref='comments')
