from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from utils.db import db, Item, Orphanage, Donation, PickupStatus

donation_bp = Blueprint('donation', __name__)

@donation_bp.route('/')
def donation_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    orphanages = Orphanage.query.all()
    my_items = Item.query.filter_by(user_id=user_id, purpose='donate', status='Available').all()
    
    return render_template('donation.html', orphanages=orphanages, my_items=my_items)

@donation_bp.route('/donate', methods=['POST'])
def make_donation():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    item_id = request.form.get('item_id')
    orphanage_id = request.form.get('orphanage_id')
    
    if not item_id or not orphanage_id:
        flash('Please select an item and an orphanage.')
        return redirect(url_for('donation.donation_page'))
        
    item = Item.query.get(item_id)
    if item:
        donation = Donation(
            user_id=user_id,
            item_id=item.id,
            orphanage_id=orphanage_id,
            status="Requested"
        )
        db.session.add(donation)
        db.session.commit()
        
        # log status
        stat_log = PickupStatus(donation_id=donation.id, status="Requested")
        db.session.add(stat_log)
        
        item.status = "Donated"
        db.session.commit()
        flash('Donation requested! NGO will collect your clothes within 2-3 days.')
        
    return redirect(url_for('dashboard'))
