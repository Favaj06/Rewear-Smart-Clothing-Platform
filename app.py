import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from utils.db import db


app = Flask(__name__)
app.secret_key = 'super_secret_rewear_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rewear.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Import routes later to avoid circular imports, but we will register blueprints
from routes.exchange import exchange_bp
from routes.donation import donation_bp
from routes.api import api_bp

app.register_blueprint(exchange_bp, url_prefix='/exchange')
app.register_blueprint(donation_bp, url_prefix='/donation')
app.register_blueprint(api_bp, url_prefix='/api')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # dummy login
        session['user_id'] = 1
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        from utils.db import Item
        purpose = request.form.get('purpose')
        category = request.form.get('category')
        size = request.form.get('size')
        condition = request.form.get('condition')
        description = request.form.get('description')
        
        item = Item(
            user_id=session['user_id'],
            purpose=purpose,
            category=category,
            size=size,
            condition=condition,
            description=description,
            status="Available"
        )
        db.session.add(item)
        db.session.commit()
        flash('Item uploaded successfully!')
        return redirect(url_for('dashboard'))
        
    return render_template('upload.html')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Initialize data generation here if needed later
    app.run(debug=True, port=5000)
