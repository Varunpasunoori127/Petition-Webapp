# Petition Web App

A Flask-based web application for creating and signing online petitions.

## 🚀 Built With

*   **Backend:** Flask, Python
*   **Frontend:** HTML, CSS, JavaScript
*   **Database:** SQLite / SQLAlchemy
*   **Tools:** Git, GitHub

## How to Run

1.  **Create Virtual Environment** (optional but recommended)
    ```bash
    python -m venv venv
    # Activate: venv\Scripts\activate (Windows) | source venv/bin/activate (Mac/Linux)
    ```

2.  **Install Requirements**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Fix Werkzeug Compatibility** (if you get an `ImportError`)
    ```bash
    pip install werkzeug==2.3.7
    ```

4.  **Set Up the Database**
    ```bash
    flask shell
    ```
    In the Flask shell, run:
    ```python
    from app import create_app, db
    app = create_app()
    app.app_context().push()
    db.create_all()
    exit()
    ```

5.  **Run the App**
    ```bash
    flask run
    ```
    Visit `http://localhost:5000` and sign up as a user.

6.  **Seed Sample Petitions** (after signing up)
    ```bash
    python seed.py
    ```