from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from utils.db import db, Item, Exchange
from utils.ml_pipeline import recommend_exchanges

exchange_bp = Blueprint('exchange', __name__)

@exchange_bp.route('/')
def list_exchanges():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    recommendations = recommend_exchanges(user_id)
    my_items = Item.query.filter_by(user_id=user_id, purpose='exchange', status='Available').all()
    
    return render_template('exchange.html', recommendations=recommendations, my_items=my_items)

@exchange_bp.route('/request', methods=['POST'])
def request_exchange():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    my_item_id = request.form.get('my_item_id')
    target_item_id = request.form.get('target_item_id')
    
    if not my_item_id or not target_item_id:
        flash('Please select an item to exchange.')
        return redirect(url_for('exchange.list_exchanges'))
        
    target_item = Item.query.get(target_item_id)
    my_item = Item.query.get(my_item_id)
    
    if target_item and my_item:
        exc = Exchange(
            requester_id=user_id,
            requester_item_id=my_item.id,
            receiver_id=target_item.user_id,
            receiver_item_id=target_item.id,
            status="Requested"
        )
        db.session.add(exc)
        my_item.status = "Pending"
        target_item.status = "Pending"
        db.session.commit()
        flash('Exchange requested successfully!')
        
    return redirect(url_for('exchange.list_exchanges'))
