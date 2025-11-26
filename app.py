from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
# ADD THESE IMPORTS (paste with your other imports)
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from flask import flash, request, jsonify

import os
import json
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tourism.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info' # redirects to /login if user not logged in

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))



# Database Models

class Destination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(150))
    image_url = db.Column(db.String(300))
    category = db.Column(db.String(100))
    subcategory = db.Column(db.String(100))
    famous_for = db.Column(db.String(200))
    region = db.Column(db.String(100))
    country = db.Column(db.String(100))
    rating = db.Column(db.Float, default=0.0)
    featured = db.Column(db.Boolean, default=False)
    heritage_site = db.Column(db.Boolean, default=False)
    best_time_to_visit = db.Column(db.String(150))
    things_to_do = db.Column(db.Text)
    travel_tips = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    adventure_level = db.Column(db.String(100))  # ✅ NEW FIELD
    date_added = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Destination {self.name}>"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=db.func.now())

    def set_password(self, password):
        """Encrypt the password before saving."""
        self.password = generate_password_hash(password)

    def check_password(self, password):
        """Verify entered password."""
        return check_password_hash(self.password, password)
    
class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destination.id'))


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.now())
    likes = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    destination_id = db.Column(db.Integer, db.ForeignKey('destination.id'))

class UserHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    destination_id = db.Column(db.Integer, db.ForeignKey('destination.id'))
    timestamp = db.Column(db.DateTime, default=db.func.now())
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destination.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('reviews', lazy=True))
    destination = db.relationship('Destination', backref=db.backref('reviews', lazy=True))

class TravelChecklist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    destination_type = db.Column(db.String(50))
    season = db.Column(db.String(50))
    checklist_name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('checklists', lazy=True))
    items = db.relationship('ChecklistItem', backref='checklist', lazy=True, cascade='all, delete-orphan')

class ChecklistItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    checklist_id = db.Column(db.Integer, db.ForeignKey('travel_checklist.id'), nullable=False)
    item_name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50))
    checked = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class UserNotes(db.Model):
    __tablename__ = 'user_notes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)        # <-- ADD THIS
    note = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destination.id'), nullable=True)

    def __repr__(self):
        return f'<UserNotes {self.id}>'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Context processors for templates
@app.context_processor
def utility_processor():
    def get_category_icon(category):
        icons = {
            'essentials': 'fas fa-key',
            'clothing': 'fas fa-tshirt',
            'toiletries': 'fas fa-soap',
            'special': 'fas fa-star',
            'seasonal': 'fas fa-cloud-sun',
            'documents': 'fas fa-passport',
            'electronics': 'fas fa-laptop',
            'health': 'fas fa-first-aid',
            'misc': 'fas fa-cube',
            'custom': 'fas fa-plus-circle'
        }
        return icons.get(category, 'fas fa-cube')
    
    def get_category_title(category):
        titles = {
            'essentials': 'Essential Items',
            'clothing': 'Clothing & Apparel',
            'toiletries': 'Toiletries & Personal Care',
            'special': 'Specialized Gear',
            'seasonal': 'Seasonal Items',
            'documents': 'Travel Documents',
            'electronics': 'Electronics & Gadgets',
            'health': 'Health & Safety',
            'misc': 'Miscellaneous',
            'custom': 'Custom Items'
        }
        return titles.get(category, category.title())
    
    return dict(
        get_category_icon=get_category_icon,
        get_category_title=get_category_title
    )

# Routes
@app.route('/')
def index():
    featured_destinations = Destination.query.filter_by(featured=True).limit(8).all()
    heritage_sites = Destination.query.filter_by(heritage_site=True).limit(6).all()
    adventure_destinations = Destination.query.filter(
        (Destination.category == 'adventure') | 
        (Destination.subcategory == 'adventure')
    ).limit(6).all()
    
    return render_template('index.html', 
                         featured_destinations=featured_destinations,
                         heritage_sites=heritage_sites,
                         adventure_destinations=adventure_destinations)

# ======= AUTH ROUTES =======



@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.')
    return redirect(url_for('index'))


@app.route('/featured')
def featured_destinations():
    featured = Destination.query.filter_by(featured=True).all()
    return render_template('destinations/featured.html', destinations=featured)

@app.route('/heritage')
def heritage_sites():
    heritage = Destination.query.filter_by(heritage_site=True).all()
    return render_template('destinations/heritage.html', destinations=heritage)

@app.route('/adventure')
def adventure_destinations():
    adventure = Destination.query.filter(
        (Destination.category == 'adventure') | 
        (Destination.subcategory == 'adventure') |
        (Destination.adventure_level.isnot(None))
    ).all()
    return render_template('destinations/adventure.html', destinations=adventure)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        if User.query.filter_by(email=email).first():
            flash('Email already registered!')
            return redirect(url_for('register'))

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created! You can now log in.')
        return redirect(url_for('login'))
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash('Welcome back!')
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials.')
    return render_template('auth/login.html')

@app.route('/destinations')
def destinations():
    category = request.args.get('category')
    search = request.args.get('search')
    country = request.args.get('country')
    region = request.args.get('region')
    adventure_level = request.args.get('adventure_level')
    
    query = Destination.query
    
    if category and category != 'all':
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Destination.name.contains(search) | 
                           Destination.location.contains(search) |
                           Destination.famous_for.contains(search))
    if country:
        query = query.filter_by(country=country)
    if region and region != 'all':
        query = query.filter_by(region=region)
    if adventure_level and adventure_level != 'all':
        query = query.filter_by(adventure_level=adventure_level)
    
    destinations = query.all()
    
    countries = [row[0] for row in db.session.query(Destination.country).distinct()]
    regions = [row[0] for row in db.session.query(Destination.region).distinct() if row[0]]
    
    return render_template('destinations/list.html', 
                         destinations=destinations,
                         countries=countries,
                         regions=regions)

@app.route('/destination/<int:id>', methods=['GET', 'POST'])
def destination_detail(id):
    destination = Destination.query.get_or_404(id)

    # POST => new comment
    if request.method == 'POST':
        if not current_user.is_authenticated:
            flash('Please login to post comments', 'danger')
            return redirect(url_for('login'))
        content = request.form.get('comment')
        if content and content.strip():
            c = Comment(content=content.strip(), user_id=current_user.id, destination_id=id)
            db.session.add(c)
            db.session.commit()
            flash('Comment posted', 'success')
            return redirect(url_for('destination_detail', id=id))

    # record user history if logged in
    if current_user.is_authenticated:
        hist = UserHistory(user_id=current_user.id, destination_id=id)
        db.session.add(hist)
        db.session.commit()

    # comments for this destination (newest first)
    comments = Comment.query.filter_by(destination_id=id).order_by(Comment.timestamp.desc()).all()

    # user personal note (if exists)
    user_note = None
    if current_user.is_authenticated:
        user_note = Note.query.filter_by(user_id=current_user.id, destination_id=id).first()

    # similar destinations (basic example: same category)
    similar_destinations = Destination.query.filter(Destination.id != id, Destination.category == destination.category).limit(4).all()

    return render_template('destinations/detail.html',
                           destination=destination,
                           comments=comments,
                           user_note=user_note,
                           similar_destinations=similar_destinations)




@app.route('/travel-tools')
def travel_tools():
    return render_template('travel/tools.html')

@app.route('/destination/<int:id>/save_note', methods=['POST'])
@login_required
def save_note(id):
    destination = Destination.query.get_or_404(id)
    content = request.form.get('note')
    if not content:
        flash('Cannot save empty note', 'danger')
        return redirect(url_for('destination_detail', id=id))
    # if existing note, update; else create
    note = Note.query.filter_by(user_id=current_user.id, destination_id=id).first()
    if note:
        note.content = content
        db.session.commit()
        flash('Note updated', 'success')
    else:
        n = Note(content=content, user_id=current_user.id, destination_id=id)
        db.session.add(n)
        db.session.commit()
        flash('Note saved', 'success')
    return redirect(url_for('destination_detail', id=id))

@app.route('/like_comment', methods=['POST'])
def like_comment():
    # expects JSON: {"comment_id": 123}
    data = request.get_json(silent=True)
    if not data:
        return jsonify(success=False, error='Invalid request'), 400
    comment_id = data.get('comment_id')
    if not comment_id:
        return jsonify(success=False, error='Missing id'), 400
    comment = Comment.query.get(comment_id)
    if not comment:
        return jsonify(success=False, error='Not found'), 404
    if not current_user.is_authenticated:
        return jsonify(success=False, login_required=True), 200
    # increment likes
    comment.likes = (comment.likes or 0) + 1
    db.session.commit()
    return jsonify(success=True, likes=comment.likes)

@app.route('/checklist', methods=['GET', 'POST'])
@login_required
def checklist():
    if request.method == 'POST':
        destination_type = request.form.get('destination_type')
        season = request.form.get('season')
        checklist_name = request.form.get('checklist_name')
        items_data = request.form.get('items')
        
        if not checklist_name:
            checklist_name = f"{destination_type.title()} {season.title()} Trip"
        
        checklist = TravelChecklist(
            user_id=current_user.id,
            destination_type=destination_type,
            season=season,
            checklist_name=checklist_name
        )
        db.session.add(checklist)
        db.session.commit()
        
        # Save individual items
        if items_data:
            items_dict = json.loads(items_data)
            for category, items in items_dict.items():
                for item_data in items:
                    item = ChecklistItem(
                        checklist_id=checklist.id,
                        item_name=item_data['name'],
                        category=category,
                        checked=item_data.get('checked', False)
                    )
                    db.session.add(item)
        
        db.session.commit()
        flash('Checklist saved successfully!', 'success')
        return redirect(url_for('checklist'))
    
    user_checklists = TravelChecklist.query.filter_by(user_id=current_user.id).all()
    return render_template('travel/checklist.html', checklists=user_checklists)

@app.route('/checklist/<int:checklist_id>')
@login_required
def view_checklist(checklist_id):
    checklist = TravelChecklist.query.get_or_404(checklist_id)
    if checklist.user_id != current_user.id:
        flash('You cannot view this checklist.', 'error')
        return redirect(url_for('checklist'))
    
    return render_template('travel/view_checklist.html', checklist=checklist)

@app.route('/checklist/<int:checklist_id>/update', methods=['POST'])
@login_required
def update_checklist_item(checklist_id):
    checklist = TravelChecklist.query.get_or_404(checklist_id)
    if checklist.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    item_id = data.get('item_id')
    checked = data.get('checked')
    
    item = ChecklistItem.query.get(item_id)
    if item and item.checklist_id == checklist_id:
        item.checked = checked
        db.session.commit()
        return jsonify({'success': True})
    
    return jsonify({'error': 'Item not found'}), 404

@app.route('/checklist/<int:checklist_id>/delete', methods=['POST'])
@login_required
def delete_checklist(checklist_id):
    checklist = TravelChecklist.query.get_or_404(checklist_id)
    if checklist.user_id != current_user.id:
        flash('You cannot delete this checklist.', 'error')
        return redirect(url_for('checklist'))
    
    db.session.delete(checklist)
    db.session.commit()
    
    flash('Checklist deleted successfully!', 'success')
    return redirect(url_for('checklist'))

@app.route('/notes', methods=['GET', 'POST'])
@login_required
def notes():
    if request.method == 'POST':
        title = request.form.get('title')
        note_text = request.form.get('note')
        destination_id = request.form.get('destination_id')

        if not title or not note_text:
            flash('Title and content are required.', 'danger')
            return redirect(url_for('notes'))

        new_note = UserNotes(
            title=title,
            note=note_text,
            user_id=current_user.id,
            destination_id=destination_id if destination_id else None
        )

        db.session.add(new_note)
        db.session.commit()
        flash('Note added successfully!', 'success')
        return redirect(url_for('notes'))

    # GET: show notes
    user_notes = UserNotes.query.filter_by(user_id=current_user.id)\
                                .order_by(UserNotes.created_at.desc()).all()

    destinations = Destination.query.all()

    return render_template('notes.html', notes=user_notes, destinations=destinations)



@app.route('/notes/<int:note_id>')
@login_required
def view_note(note_id):
    note = UserNotes.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('You cannot view this note.', 'error')
        return redirect(url_for('notes'))
    
    return render_template('travel/view_note.html', note=note)

@app.route('/notes/<int:note_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_note(note_id):
    note = UserNotes.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('You cannot edit this note.', 'error')
        return redirect(url_for('notes'))
    
    if request.method == 'POST':
        note.title = request.form.get('title')
        note.content = request.form.get('content')
        note.destination_id = request.form.get('destination_id')
        note.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Note updated successfully!', 'success')
        return redirect(url_for('notes'))
    
    destinations = Destination.query.all()
    return render_template('travel/edit_note.html', note=note, destinations=destinations)

@app.route('/notes/<int:note_id>/delete', methods=['POST'])
@login_required
def delete_note(note_id):
    note = UserNotes.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('You cannot delete this note.', 'error')
        return redirect(url_for('notes'))
    
    db.session.delete(note)
    db.session.commit()
    flash('Note deleted successfully!', 'success')
    return redirect(url_for('notes'))

@app.route('/api/checklist-items')
def get_checklist_items():
    destination_type = request.args.get('type')
    season = request.args.get('season')
    
    items = {
        'essentials': [
            {'name': 'Passport/ID', 'checked': False},
            {'name': 'Money/Wallet', 'checked': False},
            {'name': 'Phone', 'checked': False},
            {'name': 'Charger', 'checked': False},
            {'name': 'Power Bank', 'checked': False},
            {'name': 'Medicines', 'checked': False}
        ],
        'clothing': [
            {'name': 'T-shirts', 'checked': False},
            {'name': 'Jeans/Trousers', 'checked': False},
            {'name': 'Underwear', 'checked': False},
            {'name': 'Socks', 'checked': False},
            {'name': 'Jacket', 'checked': False},
            {'name': 'Comfortable Shoes', 'checked': False}
        ],
        'toiletries': [
            {'name': 'Toothbrush', 'checked': False},
            {'name': 'Toothpaste', 'checked': False},
            {'name': 'Shampoo', 'checked': False},
            {'name': 'Soap', 'checked': False},
            {'name': 'Deodorant', 'checked': False},
            {'name': 'Sunscreen', 'checked': False}
        ]
    }
    
    if destination_type == 'beach':
        items['special'] = [
            {'name': 'Swimwear', 'checked': False},
            {'name': 'Beach Towel', 'checked': False},
            {'name': 'Sunglasses', 'checked': False},
            {'name': 'Beach Bag', 'checked': False}
        ]
    elif destination_type == 'mountain':
        items['special'] = [
            {'name': 'Warm Clothes', 'checked': False},
            {'name': 'Hiking Boots', 'checked': False},
            {'name': 'Backpack', 'checked': False},
            {'name': 'Water Bottle', 'checked': False}
        ]
    elif destination_type == 'city':
        items['special'] = [
            {'name': 'City Map', 'checked': False},
            {'name': 'Comfortable Walking Shoes', 'checked': False},
            {'name': 'Day Bag', 'checked': False},
            {'name': 'Camera', 'checked': False}
        ]
    
    if season == 'summer':
        items['seasonal'] = [
            {'name': 'Sunscreen', 'checked': False},
            {'name': 'Hat', 'checked': False},
            {'name': 'Light Clothes', 'checked': False},
            {'name': 'Water Bottle', 'checked': False}
        ]
    elif season == 'winter':
        items['seasonal'] = [
            {'name': 'Thermal Wear', 'checked': False},
            {'name': 'Warm Jacket', 'checked': False},
            {'name': 'Gloves', 'checked': False},
            {'name': 'Scarf', 'checked': False}
        ]
    elif season == 'monsoon':
        items['seasonal'] = [
            {'name': 'Raincoat', 'checked': False},
            {'name': 'Umbrella', 'checked': False},
            {'name': 'Waterproof Bag', 'checked': False},
            {'name': 'Quick-dry Clothes', 'checked': False}
        ]
    
    return jsonify(items)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)