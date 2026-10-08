from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.profile import profile_bp
from app.models import Profile, User
from app import db

@profile_bp.route('', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    profile = Profile.query.get(user_id)
    
    if not profile:
        return jsonify({'message': 'Profile not found'}), 404
        
    return jsonify({
        'id': profile.id,
        'email': user.email if user else None,
        'full_name': profile.full_name,
        'avatar_url': profile.avatar_url,
        'genre': profile.genre,
        'birthday': profile.birthday.isoformat() if profile.birthday else None,
        'updated_at': profile.updated_at.isoformat() if profile.updated_at else None
    }), 200

@profile_bp.route('', methods=['PUT'])
@jwt_required()
def update_profile():
    from app.auth.routes import update_auth_profile
    return update_auth_profile()
