from flask import Blueprint, request, jsonify, redirect, url_for
from ..extensions import db
from .services import *

metro_bp = Blueprint('metro', __name__)


@metro_bp.route('/stations', methods=['GET', 'OPTIONS'])
def get_stations():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    try:
        # 执行Cypher查询获取所有站点
        success, result = get_all_stations(session=db.session)

        if success:
            return jsonify({
                'success': True,
                'datas': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@metro_bp.route('/connections', methods=['GET', 'OPTIONS'])
def get_connections():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    try:
        # 执行Cypher查询获取所有连接关系
        success, result = get_all_connections(session=db.session)

        if success:
            return jsonify({
                'success': True,
                'datas': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500
