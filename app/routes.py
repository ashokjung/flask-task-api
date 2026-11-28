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
    