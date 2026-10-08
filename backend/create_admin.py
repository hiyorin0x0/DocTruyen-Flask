from app import create_app, db
from app.models import User, Profile
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    admin_email = "admin@raiku.com"
    admin_pass = "admin123456"
    
    user = User.query.filter_by(email=admin_email).first()
    if user:
        user.password_hash = generate_password_hash(admin_pass)
        if user.profile:
            user.profile.full_name = "Quản Trị Viên (Admin)"
            user.profile.avatar_url = "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=200&auto=format&fit=crop&q=80"
        else:
            profile = Profile(
                id=user.id,
                full_name="Quản Trị Viên (Admin)",
                avatar_url="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=200&auto=format&fit=crop&q=80"
            )
            db.session.add(profile)
        print(f"Updated existing admin user: {admin_email}")
    else:
        user = User(
            email=admin_email,
            password_hash=generate_password_hash(admin_pass)
        )
        db.session.add(user)
        db.session.flush()

        profile = Profile(
            id=user.id,
            full_name="Quản Trị Viên (Admin)",
            avatar_url="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=200&auto=format&fit=crop&q=80"
        )
        db.session.add(profile)
        print(f"Created new admin user: {admin_email}")

    db.session.commit()
    print(f"Admin Account Ready!\nEmail: {admin_email}\nPassword: {admin_pass}")
