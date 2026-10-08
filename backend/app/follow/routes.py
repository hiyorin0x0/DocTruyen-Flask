from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.follow import follow_bp
from app.models import Follow
from app import db

@follow_bp.route('', methods=['GET'])
@jwt_required()
def get_follows():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = 30
    
    pagination = Follow.query.filter_by(user_id=user_id).order_by(Follow.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    follows = [{
        'id': f.id,
        'manga_id': f.manga_id,
        'manga_name': f.manga_name,
        'image': f.image,
        'manga_param': f.manga_param,
        'source_id': f.source_id,
        'created_at': f.created_at.isoformat() if f.created_at else None
    } for f in pagination.items]
    
    return jsonify({
        'data': follows,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@follow_bp.route('', methods=['POST'])
@jwt_required()
def follow_manga():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    manga_id = data.get('manga_id')
    if not manga_id:
        return jsonify({'message': 'manga_id is required'}), 400
        
    existing = Follow.query.filter_by(user_id=user_id, manga_id=manga_id).first()
    if existing:
        return jsonify({'message': 'Already following'}), 409
        
    new_follow = Follow(
        user_id=user_id,
        manga_id=manga_id,
        manga_name=data.get('manga_name'),
        image=data.get('image'),
        manga_param=data.get('manga_param'),
        source_id=data.get('source_id')
    )
    
    db.session.add(new_follow)
    db.session.commit()
    
    return jsonify({'message': 'Followed successfully', 'id': new_follow.id}), 201

@follow_bp.route('/<string:manga_id>', methods=['DELETE'])
@jwt_required()
def unfollow_manga(manga_id):
    user_id = get_jwt_identity()
    
    follow = Follow.query.filter_by(user_id=user_id, manga_id=manga_id).first()
    if not follow:
        return jsonify({'message': 'Not following this manga'}), 404
        
    db.session.delete(follow)
    db.session.commit()
    
    return jsonify({'message': 'Unfollowed successfully'}), 200

@follow_bp.route('/check/<string:manga_id>', methods=['GET'])
@jwt_required()
def check_follow(manga_id):
    user_id = get_jwt_identity()
    
    follow = Follow.query.filter_by(user_id=user_id, manga_id=manga_id).first()
    return jsonify({'is_following': follow is not None}), 200
