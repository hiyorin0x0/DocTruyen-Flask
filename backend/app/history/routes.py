from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.history import history_bp
from app.models import HistoryManga, HistoryChapter, get_utc_now
from app import db

@history_bp.route('', methods=['GET'])
@jwt_required()
def get_history():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = 30
    
    pagination = HistoryManga.query.filter_by(user_id=user_id).order_by(HistoryManga.updated_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    history_list = [{
        'id': h.id,
        'manga_id': h.manga_id,
        'manga_name': h.manga_name,
        'image': h.image,
        'manga_param': h.manga_param,
        'source_id': h.source_id,
        'last_ch_id': h.last_ch_id,
        'last_ch_name': h.last_ch_name,
        'last_ch_param': h.last_ch_param,
        'updated_at': h.updated_at.isoformat() if h.updated_at else None
    } for h in pagination.items]
    
    return jsonify({
        'data': history_list,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@history_bp.route('', methods=['POST'])
@jwt_required()
def upsert_history_manga():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    manga_id = data.get('manga_id')
    source_id = data.get('source_id')
    
    if not manga_id or not source_id:
        return jsonify({'message': 'manga_id and source_id required'}), 400
        
    history = HistoryManga.query.filter_by(user_id=user_id, manga_id=manga_id, source_id=source_id).first()
    
    if history:
        history.manga_name = data.get('manga_name', history.manga_name)
        history.image = data.get('image', history.image)
        history.manga_param = data.get('manga_param', history.manga_param)
        history.last_ch_id = data.get('last_ch_id', history.last_ch_id)
        history.last_ch_name = data.get('last_ch_name', history.last_ch_name)
        history.last_ch_param = data.get('last_ch_param', history.last_ch_param)
        # trigger updated_at
        history.updated_at = get_utc_now()
    else:
        history = HistoryManga(
            user_id=user_id,
            manga_id=manga_id,
            source_id=source_id,
            manga_name=data.get('manga_name'),
            image=data.get('image'),
            manga_param=data.get('manga_param'),
            last_ch_id=data.get('last_ch_id'),
            last_ch_name=data.get('last_ch_name'),
            last_ch_param=data.get('last_ch_param')
        )
        db.session.add(history)
        
    db.session.flush() # get history.id
    
    # Auto-update history_chapter
    if history.last_ch_id:
        chapter = HistoryChapter.query.filter_by(h_manga_id=history.id, ep_id=history.last_ch_id).first()
        if not chapter:
            chapter = HistoryChapter(h_manga_id=history.id, ep_id=history.last_ch_id)
            db.session.add(chapter)
        else:
            chapter.updated_at = get_utc_now()
            
    db.session.commit()
    return jsonify({'message': 'Upserted successfully', 'id': history.id}), 200

@history_bp.route('/ep-read/<string:manga_id>/<string:source_id>', methods=['GET'])
@jwt_required()
def get_ls_ep_read(manga_id, source_id):
    user_id = get_jwt_identity()
    history = HistoryManga.query.filter_by(user_id=user_id, manga_id=manga_id, source_id=source_id).first()
    if not history:
        return jsonify({'data': []}), 200
        
    chapters = HistoryChapter.query.filter_by(h_manga_id=history.id).all()
    result = [{
        'ep_id': ch.ep_id,
        'current_page': ch.current_page,
        'max_page': ch.max_page,
        'updated_at': ch.updated_at.isoformat() if ch.updated_at else None
    } for ch in chapters]
    
    return jsonify({'data': result}), 200

@history_bp.route('/last-read/<string:manga_id>/<string:source_id>', methods=['GET'])
@jwt_required()
def get_last_ep_read(manga_id, source_id):
    user_id = get_jwt_identity()
    history = HistoryManga.query.filter_by(user_id=user_id, manga_id=manga_id, source_id=source_id).first()
    
    if not history or not history.last_ch_id:
        return jsonify({'data': None}), 200
    
    chapter = HistoryChapter.query.filter_by(h_manga_id=history.id, ep_id=history.last_ch_id).first()
    
    return jsonify({'data': {
        'h_manga_id': history.id,
        'id': history.last_ch_id,
        'name': history.last_ch_name,
        'param': history.last_ch_param,
        'source': history.source_id,
        'manga_param': history.manga_param,
        'updated_at': history.updated_at.isoformat() if history.updated_at else None,
        'current_page': chapter.current_page if chapter else 0,
        'max_page': chapter.max_page if chapter else 0
    }}), 200

@history_bp.route('/progress/<string:manga_id>/<string:source_id>/<string:ep_id>', methods=['GET'])
@jwt_required()
def get_progress_read_ep(manga_id, source_id, ep_id):
    user_id = get_jwt_identity()
    history = HistoryManga.query.filter_by(user_id=user_id, manga_id=manga_id, source_id=source_id).first()
    
    if not history:
        return jsonify({'current_page': 0, 'max_page': 0}), 200
        
    chapter = HistoryChapter.query.filter_by(h_manga_id=history.id, ep_id=ep_id).first()
    if not chapter:
        return jsonify({'current_page': 0, 'max_page': 0}), 200
        
    return jsonify({
        'current_page': chapter.current_page,
        'max_page': chapter.max_page
    }), 200

@history_bp.route('/progress', methods=['PUT'])
@jwt_required()
def set_progress_read_ep():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    manga_id = data.get('manga_id')
    source_id = data.get('source_id')
    ep_id = data.get('ep_id')
    current_page = data.get('current_page', 0)
    max_page = data.get('max_page', 0)
    
    if not all([manga_id, source_id, ep_id]):
        return jsonify({'message': 'Missing required fields'}), 400
        
    history = HistoryManga.query.filter_by(user_id=user_id, manga_id=manga_id, source_id=source_id).first()
    if not history:
        return jsonify({'message': 'History manga not found'}), 404
        
    chapter = HistoryChapter.query.filter_by(h_manga_id=history.id, ep_id=ep_id).first()
    if chapter:
        chapter.current_page = current_page
        if max_page > chapter.max_page:
            chapter.max_page = max_page
        chapter.updated_at = get_utc_now()
    else:
        chapter = HistoryChapter(
            h_manga_id=history.id,
            ep_id=ep_id,
            current_page=current_page,
            max_page=max_page
        )
        db.session.add(chapter)
        
    db.session.commit()
    return jsonify({'message': 'Progress updated successfully'}), 200
