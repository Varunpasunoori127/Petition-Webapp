# app/routes.py
from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, login_user, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from app.models import db, Petition, User, Comment
from sqlalchemy import or_

# Petition Routes
petition_bp = Blueprint('petition', __name__)

@petition_bp.route('/')
def home():
    petitions = Petition.query.filter_by(is_approved=True).order_by(Petition.timestamp.desc()).all()
    total_signatures = sum(len(p.signatories) for p in petitions)
    return render_template('index.html', petitions=petitions, total_signatures=total_signatures)

@petition_bp.route('/petition/<int:petition_id>', methods=['GET', 'POST'])
def petition_details(petition_id):
    petition = Petition.query.get_or_404(petition_id)
    comments = Comment.query.filter_by(petition_id=petition.id).order_by(Comment.timestamp.desc()).all()

    if request.method == 'POST':
        if not current_user.is_authenticated:
            flash('Login to comment.', 'danger')
            return redirect(url_for('auth.user_login'))

        content = request.form.get('content')
        if content:
            comment = Comment(user_id=current_user.id, petition_id=petition.id, content=content)
            db.session.add(comment)
            db.session.commit()
            flash('Comment added!', 'success')
            return redirect(url_for('petition.petition_details', petition_id=petition.id))

    return render_template('details.html', petition=petition, comments=comments)

@petition_bp.route('/sign/<int:petition_id>', methods=['POST'])
@login_required
def sign_petition(petition_id):
    petition = Petition.query.get_or_404(petition_id)
    if current_user in petition.signatories:
        return jsonify({"success": False, "message": "Already signed."})
    petition.signatories.append(current_user)
    db.session.commit()
    return jsonify({"success": True, "signatures": len(petition.signatories)})

@petition_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_petition():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        email = request.form['email']
        phone = request.form['phone']
        image_file = request.files.get('image')

        filename = None
        if image_file:
            filename = secure_filename(image_file.filename)
            image_path = os.path.join('app/static/images', filename)
            image_file.save(image_path)

        new_petition = Petition(title=title, description=description, email=email,
                                phone=phone, image_filename=filename, creator=current_user, is_approved=False)
        db.session.add(new_petition)
        db.session.commit()
        flash('Petition submitted for review.', 'info')
        return redirect(url_for('petition.home'))

    return render_template('create.html')

@petition_bp.route('/delete/<int:petition_id>')
@login_required
def delete_petition(petition_id):
    petition = Petition.query.get_or_404(petition_id)
    if current_user.is_admin or petition.creator == current_user:
        db.session.delete(petition)
        db.session.commit()
        flash('Petition deleted.', 'info')
    return redirect(url_for('auth.admin_dashboard') if current_user.is_admin else url_for('petition.home'))

@petition_bp.route('/approve/<int:petition_id>', methods=['POST'])
@login_required
def approve_petition(petition_id):
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('petition.home'))

    petition = Petition.query.get_or_404(petition_id)
    petition.is_approved = True
    db.session.commit()
    flash('Petition approved.', 'success')
    return redirect(url_for('auth.admin_dashboard'))

@petition_bp.route('/my-dashboard')
@login_required
def user_dashboard():
    created_petitions = Petition.query.filter_by(user_id=current_user.id).all()
    signed_petitions = Petition.query.filter(Petition.signatories.contains(current_user)).all()
    return render_template('user_dashboard.html', created=created_petitions, signed=signed_petitions)

# Auth Routes
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/user/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], is_admin=False).first()
        if user and check_password_hash(user.password, request.form['password']):
            if user.is_blocked:
                flash('This account has been blocked.', 'danger')
                return redirect(url_for('auth.user_login'))
            login_user(user)
            return redirect(url_for('petition.home'))
        flash('Invalid credentials.', 'danger')
    return render_template('user_login.html')

@auth_bp.route('/user/signup', methods=['GET', 'POST'])
def user_signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        existing = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing:
            flash('Username or Email already exists.', 'danger')
            return redirect(url_for('auth.user_signup'))

        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_pw, is_admin=False)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created. Please login.', 'success')

        return redirect(url_for('auth.user_login'))

    return render_template('user_signup.html')

@auth_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], is_admin=True).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('auth.admin_dashboard'))
        flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')

@auth_bp.route('/admin/signup', methods=['GET', 'POST'])
def admin_signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        existing = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing:
            flash('Username or Email already exists.', 'danger')
            return redirect(url_for('auth.admin_signup'))

        hashed_pw = generate_password_hash(password)
        new_admin = User(username=username, email=email, password=hashed_pw, is_admin=True)
        db.session.add(new_admin)
        db.session.commit()
        flash('Admin account created. Please login.', 'success')
        return redirect(url_for('auth.admin_login'))
    return render_template('admin_signup.html')

@auth_bp.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('petition.home'))

    petitions = Petition.query.order_by(Petition.timestamp.desc()).all()
    users = User.query.filter(or_(User.is_admin == False, User.is_admin == None)).order_by(User.id.desc()).all()
    return render_template('admin_dashboard.html', petitions=petitions, users=users)

@auth_bp.route('/admin/block_user/<int:user_id>', methods=['POST'])
@login_required
def block_user(user_id):
    if not current_user.is_admin:
        return redirect(url_for('petition.home'))

    user = User.query.get_or_404(user_id)
    user.is_blocked = not user.is_blocked
    db.session.commit()
    flash(f"User {'blocked' if user.is_blocked else 'unblocked'} successfully.", 'info')
    return redirect(url_for('auth.admin_dashboard'))

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('petition.home'))