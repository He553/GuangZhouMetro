from flask import Blueprint, request, jsonify, redirect, url_for
from ..extensions import db
from .services import authenticate_user       # 导入业务逻辑函数

auth_bp = Blueprint('auth', __name__)


# 添加全局 CORS 头部的装饰器
@auth_bp.after_request
def after_request(response):
    # 只设置一次头部
    response.headers['Access-Control-Allow-Origin'] = 'http://localhost:5173'  # 明确指定前端地址
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Content-Type'] = 'application/json'

    return response


@auth_bp.route('/', methods=['GET', 'OPTIONS'])
def index():
    if request.method == 'OPTIONS':
        return jsonify({}), 200
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return jsonify({}), 200  # 明确返回JSON格式的预检响应

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        success, message, user = authenticate_user(
            username=data.get('username'),
            password=data.get('password'),
            session=db.session
        )

        if success:
            response_data = {
                'success': True,
                'message': message,
                'user': {'username': user.usr, 'id': user.id}
            }
            return jsonify(response_data), 200  # 确保返回JSON
        else:
            return jsonify({'success': False, 'message': message}), 401
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

