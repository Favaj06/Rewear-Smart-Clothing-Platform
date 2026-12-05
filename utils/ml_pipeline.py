import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from collections import Counter
from utils.db import db, Item, Orphanage, Donation, Exchange, User

def get_eda_stats():
    """Generates basic statistics for the dashboard."""
    donations = pd.read_sql('SELECT * FROM donations', db.engine)
    exchanges = pd.read_sql('SELECT * FROM exchanges', db.engine)
    users = pd.read_sql('SELECT * FROM users', db.engine)
    items = pd.read_sql('SELECT * FROM items', db.engine)

    if items.empty:
        return {}

    # Category breakdown
    category_counts = items['category'].value_counts().to_dict()
    
    # Needs for orphanages
    orphanages = pd.read_sql('SELECT * FROM orphanages', db.engine)
    high_urgency = orphanages[orphanages['urgency_level'] == 'High']['name'].tolist()

    # Total CO2 saved (estimated: 1 item reused = approx 5kg CO2 saved)
    reused_count = len(donations) + len(exchanges)*2 # 2 items per exchange
    co2_saved = reused_count * 5 
    
    stats = {
        "total_users": len(users),
        "total_exchanges": len(exchanges),
        "total_donations": len(donations),
        "co2_saved_kg": co2_saved,
        "category_counts": category_counts,
        "high_need_orphanages": high_urgency
    }
    return stats

def predict_trending_category():
    """Predicts trending category based on highest frequency."""
    items = pd.read_sql('SELECT * FROM items', db.engine)
    if items.empty:
        return "N/A"
    return items['category'].mode()[0]

def cluster_users():
    """Groups users into clusters based on activity (simplified)."""
    users = pd.read_sql('SELECT * FROM users', db.engine)
    if len(users) < 3:
        return False
        
    donations = pd.read_sql('SELECT * FROM donations', db.engine)
    d_counts = donations['user_id'].value_counts()
    
    # Create simple feature matrix
    features = []
    user_ids = []
    for uid in users['id']:
        d_cnt = d_counts.get(uid, 0)
        e_cnt = pd.read_sql(f'SELECT * FROM exchanges WHERE requester_id={uid} OR receiver_id={uid}', db.engine).shape[0]
        features.append([d_cnt, e_cnt])
        user_ids.append(uid)
        
    X = np.array(features)
    if X.shape[0] >= 3:
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        kmeans.fit(X)
        labels = kmeans.labels_
        
        # Map clusters to names roughly
        cluster_names = {0: "Casual Wear Users", 1: "Frequent Donors", 2: "Trend Followers"}
        for i, uid in enumerate(user_ids):
            user = db.session.get(User, uid)
            user.cluster_label = cluster_names.get(labels[i], "Casual Wear Users")
        db.session.commit()
        return True
    return False

def recommend_orphanage(item_category):
    """Recommends best orphanage based on category and urgency."""
    orphanages = Orphanage.query.all()
    best_match = None
    best_score = -1
    
    urgency_scores = {"High": 3, "Medium": 2, "Low": 1}
    
    for org in orphanages:
        req_list = [x.strip() for x in org.required_items.split(",")]
        score = urgency_scores.get(org.urgency_level, 0)
        if item_category in req_list:
            score += 5 # strong match
        if score > best_score:
            best_score = score
            best_match = org
            
    return best_match

def recommend_exchanges(user_id):
    """Recommends items to a user for exchange."""
    # Find items available for exchange not belonging to user
    available = Item.query.filter(Item.purpose=='exchange', Item.status=='Available', Item.user_id!=user_id).all()
    if not available:
        return []
    # simple recommendation (could use cosine similarity on description if more data)
    # limit to 5
    # sorting randomly for demo
    np.random.shuffle(available)
    return available[:5]
