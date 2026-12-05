from flask import Blueprint, jsonify, request
from utils.db import Donation, PickupStatus
from utils.ml_pipeline import get_eda_stats, recommend_orphanage, recommend_exchanges, predict_trending_category

api_bp = Blueprint('api', __name__)

@api_bp.route('/stats')
def api_stats():
    stats = get_eda_stats()
    trending = predict_trending_category()
    stats['trending_category'] = trending
    return jsonify(stats)

@api_bp.route('/orphanage_recommend')
def api_orphanage_recommend():
    category = request.args.get('category', '')
    if not category:
        return jsonify({'error': 'no category provided'})
        
    best_match = recommend_orphanage(category)
    if best_match:
        return jsonify({
            'id': best_match.id,
            'name': best_match.name,
            'location': best_match.location,
            'urgency_level': best_match.urgency_level
        })
    return jsonify({'error': 'no match found'})

@api_bp.route('/donation_status/<int:donation_id>')
def api_donation_status(donation_id):
    donation = Donation.query.get(donation_id)
    if not donation:
        return jsonify({'error': 'donation not found'})
        
    statuses = PickupStatus.query.filter_by(donation_id=donation.id).order_by(PickupStatus.updated_at.asc()).all()
    history = [{"status": s.status, "updated_at": s.updated_at.strftime("%Y-%m-%d %H:%M:%S")} for s in statuses]
    
    return jsonify({
        'donation_id': donation.id,
        'current_status': donation.status,
        'history': history,
        'item': donation.item.category,
        'orphanage': donation.orphanage.name
    })

@api_bp.route('/my_donations/<int:user_id>')
def api_my_donations(user_id):
    donations = Donation.query.filter_by(user_id=user_id).all()
    res = []
    for d in donations:
        res.append({
            'id': d.id,
            'item': d.item.category,
            'orphanage': d.orphanage.name,
            'status': d.status,
            'date': d.created_at.strftime("%Y-%m-%d")
        })
    return jsonify(res)
