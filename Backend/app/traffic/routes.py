from flask import Blueprint, request, jsonify
from ..extensions import db
from .services import *  # 导入之前编写的服务函数

traffic_bp = Blueprint('traffic', __name__)


# 添加全局 CORS 头部的装饰器（与auth_bp保持一致），处理跨域请求
@traffic_bp.after_request
def after_request(response):
    response.headers['Access-Control-Allow-Origin'] = 'http://localhost:5173'
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Content-Type'] = 'application/json'
    return response


@traffic_bp.route('/hour/one', methods=['POST', 'OPTIONS'])
def query_hour_traffic_one():           # 查询单个站点指定小时的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200  # 处理预检请求

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        # 从请求数据中获取参数
        id = data.get('id')
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')
        hour = data.get('hour')

        # 验证必填参数
        if not all([id, year, month, day, hour]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (id, year, month, day, hour)'
            }), 400

        # 转换数值参数
        try:
            year = int(year)
            month = int(month)
            day = int(day)
            hour = int(hour)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year, month, day and hour must be integers'
            }), 400

        # 调用服务函数
        success, message, traffic_data = get_hour_traffic(
            id=id,
            year=year,
            month=month,
            day=day,
            hour=hour,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        # 返回查询结果
        return jsonify({
            'success': True,
            'message': message,
            'data': {
                'id': traffic_data.id,
                'traffic': traffic_data.traffic,
                'year': traffic_data.year,
                'month': traffic_data.month,
                'day': traffic_data.day,
                'hour': traffic_data.hour
            }
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/week/one', methods=['POST', 'OPTIONS'])
def query_week_traffic_one():           # 查询单个站点一周的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200  # 处理预检请求

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        # 从请求数据中获取参数
        id = data.get('id')
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')

        # 验证必填参数
        if not all([id, year, month, day]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (id, year, month, day)'
            }), 400

        # 转换数值参数
        try:
            year = int(year)
            month = int(month)
            day = int(day)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year, month and day must be integers'
            }), 400

        # 调用服务函数
        success, message, traffic_data = get_week_traffic(
            id=id,
            year=year,
            month=month,
            day=day,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        # 返回查询结果
        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/month/one', methods=['POST', 'OPTIONS'])
def query_month_traffic_one():           # 查询单个站点一个月的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200  # 处理预检请求

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        # 从请求数据中获取参数
        id = data.get('id')
        year = data.get('year')
        month = data.get('month')

        # 验证必填参数
        if not all([id, year, month]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (id, year, month)'
            }), 400

        # 转换数值参数
        try:
            year = int(year)
            month = int(month)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year and month must be integers'
            }), 400

        # 调用服务函数
        success, message, traffic_data = get_month_traffic(
            id=id,
            year=year,
            month=month,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        # 返回查询结果
        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/quarter/one', methods=['POST', 'OPTIONS'])
def query_quarter_traffic_one():           # 查询单个站点一个季度的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200  # 处理预检请求

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        # 从请求数据中获取参数
        id = data.get('id')
        year = data.get('year')
        quarter = data.get('quarter')

        # 验证必填参数
        if not all([id, year, quarter]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (id, year, quarter)'
            }), 400

        # 转换数值参数
        try:
            year = int(year)
            quarter = int(quarter)
            if quarter < 1 or quarter > 4:
                raise ValueError("Quarter must be between 1 and 4")
        except ValueError as e:
            return jsonify({
                'success': False,
                'message': str(e) if str(e) else 'Year and quarter must be integers'
            }), 400

        # 调用服务函数
        success, message, traffic_data = get_quarter_traffic(
            id=id,
            year=year,
            quarter=quarter,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        # 返回查询结果
        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@traffic_bp.route('/day/one', methods=['POST', 'OPTIONS'])
def query_day_traffic_one():           # 查询单个站点单日的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200  # 处理预检请求

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        # 从请求数据中获取参数
        id = data.get('id')
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')

        # 验证必填参数
        if not all([id, year, month, day]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (id, year, month, day)'
            }), 400

        # 转换数值参数
        try:
            year = int(year)
            month = int(month)
            day = int(day)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year, month and day must be integers'
            }), 400

        # 调用服务函数
        success, message, traffic_data = get_day_traffic(
            id=id,
            year=year,
            month=month,
            day=day,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        # 返回查询结果
        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@traffic_bp.route('/hour/multi', methods=['POST', 'OPTIONS'])
def query_hour_traffic_multi():           # 查询多个站点指定小时的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        ids = data.get('ids')
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')
        hour = data.get('hour')

        if not all([ids, year, month, day, hour]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (ids, year, month, day, hour)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            day = int(day)
            hour = int(hour)
            if not isinstance(ids, list):
                raise ValueError("ids must be a list")
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid parameter types (year, month, day, hour must be integers; ids must be a list)'
            }), 400

        success, message, traffic_data = get_hour_traffic_multi(
            ids=ids,
            year=year,
            month=month,
            day=day,
            hour=hour,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/day/multi', methods=['POST', 'OPTIONS'])
def query_day_traffic_multi():           # 查询多个站点单日的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        ids = data.get('ids')
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')

        if not all([ids, year, month, day]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (ids, year, month, day)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            day = int(day)
            if not isinstance(ids, list):
                raise ValueError("ids must be a list")
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid parameter types (year, month, day must be integers; ids must be a list)'
            }), 400

        success, message, traffic_data = get_day_traffic_multi(
            ids=ids,
            year=year,
            month=month,
            day=day,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/week/multi', methods=['POST', 'OPTIONS'])
def query_week_traffic_multi():           # 查询多个站点一周的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        ids = data.get('ids')
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')

        if not all([ids, year, month, day]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (ids, year, month, day)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            day = int(day)
            if not isinstance(ids, list):
                raise ValueError("ids must be a list")
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid parameter types (year, month, day must be integers; ids must be a list)'
            }), 400

        success, message, traffic_data = get_week_traffic_multi(
            ids=ids,
            year=year,
            month=month,
            day=day,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/month/multi', methods=['POST', 'OPTIONS'])
def query_month_traffic_multi():           # 查询多个站点一个月的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        ids = data.get('ids')
        year = data.get('year')
        month = data.get('month')

        if not all([ids, year, month]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (ids, year, month)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            if not isinstance(ids, list):
                raise ValueError("ids must be a list")
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid parameter types (year, month must be integers; ids must be a list)'
            }), 400

        success, message, traffic_data = get_month_traffic_multi(
            ids=ids,
            year=year,
            month=month,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/quarter/multi', methods=['POST', 'OPTIONS'])
def query_quarter_traffic_multi():           # 查询多个站点一个季度的数据
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        ids = data.get('ids')
        year = data.get('year')
        quarter = data.get('quarter')

        if not all([ids, year, quarter]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (ids, year, quarter)'
            }), 400

        try:
            year = int(year)
            quarter = int(quarter)
            if quarter < 1 or quarter > 4:
                raise ValueError("Quarter must be between 1 and 4")
            if not isinstance(ids, list):
                raise ValueError("ids must be a list")
        except ValueError as e:
            return jsonify({
                'success': False,
                'message': str(e) if str(e) else 'Invalid parameter types'
            }), 400

        success, message, traffic_data = get_quarter_traffic_multi(
            ids=ids,
            year=year,
            quarter=quarter,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/hour/all', methods=['POST', 'OPTIONS'])
def query_hour_traffic_all():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')
        hour = data.get('hour')

        if not all([year, month, day, hour]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (ids, year, month, day, hour)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            day = int(day)
            hour = int(hour)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid parameter types (year, month, day, hour must be integers; ids must be a list)'
            }), 400

        success, message, traffic_data = get_hour_traffic_all(
            year=year,
            month=month,
            day=day,
            hour=hour,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@traffic_bp.route('/day/all', methods=['POST', 'OPTIONS'])
def query_day_traffic_all():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')

        if not all([year, month, day]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (year, month, day)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            day = int(day)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year, month and day must be integers'
            }), 400

        success, message, traffic_data = get_day_traffic_all(
            year=year,
            month=month,
            day=day,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/week/all', methods=['POST', 'OPTIONS'])
def query_week_traffic_all():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')

        if not all([year, month, day]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (year, month, day)'
            }), 400

        try:
            year = int(year)
            month = int(month)
            day = int(day)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year, month and day must be integers'
            }), 400

        success, message, traffic_data = get_week_traffic_all(
            year=year,
            month=month,
            day=day,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/month/all', methods=['POST', 'OPTIONS'])
def query_month_traffic_all():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        year = data.get('year')
        month = data.get('month')

        if not all([year, month]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (year, month)'
            }), 400

        try:
            year = int(year)
            month = int(month)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Year and month must be integers'
            }), 400

        success, message, traffic_data = get_month_traffic_all(
            year=year,
            month=month,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500


@traffic_bp.route('/quarter/all', methods=['POST', 'OPTIONS'])
def query_quarter_traffic_all():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        year = data.get('year')
        quarter = data.get('quarter')

        if not all([year, quarter]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (year, quarter)'
            }), 400

        try:
            year = int(year)
            quarter = int(quarter)
            if quarter < 1 or quarter > 4:
                raise ValueError("Quarter must be between 1 and 4")
        except ValueError as e:
            return jsonify({
                'success': False,
                'message': str(e) if str(e) else 'Year and quarter must be integers'
            }), 400

        success, message, traffic_data = get_quarter_traffic_all(
            year=year,
            quarter=quarter,
            session=db.session
        )

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        return jsonify({
            'success': True,
            'message': message,
            'count': len(traffic_data),
            'data': [{
                'id': item.id,
                'traffic': item.traffic,
                'year': item.year,
                'month': item.month,
                'day': item.day,
                'hour': item.hour
            } for item in traffic_data]
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500
