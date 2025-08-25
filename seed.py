# seed.py
from app import create_app, db
from app.models import Petition, User

app = create_app()
app.app_context().push()

# Get a creator and other users
creator = User.query.filter_by(is_admin=True).first() or User.query.first()
users = User.query.filter_by(is_admin=False).all()

if not creator:
    print("⚠️ No creator found. Create at least one user or admin.")
    exit()

sample_petitions = [
    {
        "title": "Stop Tax Avoidance",
        "image_filename": "tax.jpg",
        "description": "Demand fair tax practices.",
        "email": "taxjustice@example.com",
        "phone": "1234567890",
        "sign_count": 30
    },
    {
        "title": "Fight Racism",
        "image_filename": "racism.jpg",
        "description": "Stand against racial discrimination.",
        "email": "equality@example.com",
        "phone": "9876543210",
        "sign_count": 25
    },
    {
        "title": "Anti_Rape",
        "image_filename": "ANTI-RAPE.jpg",
        "description": "No means No.",
        "email": "safety@example.com",
        "phone": "5551112233",
        "sign_count": 35
    }
]

for p in sample_petitions:
    if not Petition.query.filter_by(title=p["title"]).first():
        petition = Petition(
            title=p["title"],
            description=p["description"],
            email=p["email"],
            phone=p["phone"],
            image_filename=p["image_filename"],
            creator=creator,
            is_approved=True
        )
        db.session.add(petition)
        db.session.flush()  # Get ID without commit

        # Assign random users to simulate signatures
        for user in users[:p["sign_count"]]:
            petition.signatories.append(user)

db.session.commit()
print("✅ Seeded petitions with simulated signatures.")
