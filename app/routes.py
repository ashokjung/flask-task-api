from flask import Blueprint, jsonify, request
from sqlalchemy import text

from app.extensions import db
from app.models import Task

bp = Blueprint('api', __name__)

@bp.get('/healthz')
def healthz():
    return jsonify({'status': 'ok'}), 200

@bp.get('/readyz')
def readyz():
    try:
        db.session.execute(text('SELECT 1'))
        return jsonify({'status': 'ok'}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 503

@bp.get('/api/v1/tasks')
def list_tasks():
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([task.to_dict() for task in tasks]), 200

@bp.post('/api/v1/tasks')
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get('title') or '').strip()
    if not title or len(title) > 200:
        return jsonify({'error': 'Title is required and must be between 1 and 200 characters'}), 400
    task = Task(title=title)
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201