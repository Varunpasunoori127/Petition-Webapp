# How to Run This Flask App

## 1. Create Virtual Environment (optional but recommended)
python -m venv venv

# Activate the virtual environment:
venv\Scripts\activate     (for Windows)
source venv/bin/activate  (for Mac/Linux)

---

## 2. Install Requirements
pip install -r requirements.txt

---

## ⚠️ Fix for Werkzeug Compatibility (if needed)
If you get an error like `ImportError: cannot import name 'url_encode'`, run:
pip install werkzeug==2.3.7

---

## 3. Set Up the Database
flask shell

>>> from app import create_app, db  
>>> app = create_app()  
>>> app.app_context().push()  
>>> db.create_all()  
>>> exit()

---

## 4. Run the App (for creating first user)
flask run

Now visit `http://localhost:5000`  
✅ **Sign up at least one user or admin from the UI** (needed for seeding petitions).

---

## 5. Seed Sample Petitions (after signing up)
python seed.py

This will add petitions like "Fight Racism", "Anti-Rape", etc., with sample images and signature counts.

---

## 6. You're Done! 🎉

Use the app to:
- Browse and search petitions
- Sign and create your own
- Manage everything via the Admin Dashboard
