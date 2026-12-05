from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password = db.Column(db.String(120), nullable=False)
    cluster_label = db.Column(db.String(50), default="New User") # e.g. "Frequent Donors"
    
    items = db.relationship('Item', backref='owner', lazy=True)
    donations = db.relationship('Donation', backref='donor', lazy=True)

class Item(db.Model):
    __tablename__ = 'items'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    purpose = db.Column(db.String(20), nullable=False) # 'exchange' or 'donate'
    category = db.Column(db.String(50), nullable=False) # e.g., 'Shirts', 'Pants', 'Winter Wear'
    description = db.Column(db.String(255))
    size = db.Column(db.String(20))
    condition = db.Column(db.String(50)) # 'New', 'Good', 'Fair'
    image_url = db.Column(db.String(255), default="/static/img/default_item.png")
    status = db.Column(db.String(50), default="Available") # Available, Pending, Exchanged, Donated

class Orphanage(db.Model):
    __tablename__ = 'orphanages'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    children_count = db.Column(db.Integer, default=0)
    required_items = db.Column(db.String(255)) # comma-separated list of categories
    urgency_level = db.Column(db.String(50)) # High, Medium, Low
    
    donations = db.relationship('Donation', backref='orphanage', lazy=True)

class Donation(db.Model):
    __tablename__ = 'donations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    orphanage_id = db.Column(db.Integer, db.ForeignKey('orphanages.id'), nullable=False)
    status = db.Column(db.String(50), default="Requested") # Requested, Pickup Scheduled, Picked Up, Delivered
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    statuses = db.relationship('PickupStatus', backref='donation', lazy=True)
    item = db.relationship('Item', backref='donation_records', lazy=True)

class Exchange(db.Model):
    __tablename__ = 'exchanges'
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    requester_item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    status = db.Column(db.String(50), default="Requested") # Requested, Accepted, Completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PickupStatus(db.Model):
    __tablename__ = 'pickup_statuses'
    id = db.Column(db.Integer, primary_key=True)
    donation_id = db.Column(db.Integer, db.ForeignKey('donations.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
