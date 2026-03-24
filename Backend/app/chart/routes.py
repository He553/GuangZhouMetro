from flask import Blueprint, request, jsonify
from .services import *
from ..extensions import db  # 请根据实际情况修改导入路径

chart_bp = Blueprint('chart', __name__)


@chart_bp.route('/aggregate', methods=['POST', 'OPTIONS'])
def query_aggregated_traffic_one():
    """查询所有站点的聚合交通流量数据"""
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data provided'}), 400

    try:
        # 从请求数据中获取参数
        hour = data.get('hour')
        day = data.get('day')
        month = data.get('month')
        quarter = data.get('quarter')

        # 验证必填参数
        if not all([hour is not None, day, month, quarter]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters (hour, day, month, quarter)'
            }), 400

        # 转换数值参数
        try:
            hour = int(hour) if hour is not None else None
            day = int(day)
            month = int(month)
            quarter = int(quarter)
            if quarter < 1 or quarter > 4:
                raise ValueError("Quarter must be between 1 and 4")
        except ValueError as e:
            return jsonify({
                'success': False,
                'message': str(e) if str(e) else 'Invalid parameter types (hour, day, month, quarter must be integers)'
            }), 400

        # 调用服务函数
        success, message, aggregated_data_dict = get_aggregated_traffic_for_all_stations(
            hour=hour,
            day=day,
            month=month,
            quarter=quarter,
            session=db.session
        )

        stations_info = get_stations_info(session=db.session)

        if not success:
            return jsonify({
                'success': success,
                'message': message
            }), 404

        ends = {'A': [], 'B': [], 'C': []}

        for station in stations_info:
            p = dict()

            p['traffic_hour'] = aggregated_data_dict[station['id']]['hour']
            p['traffic_day'] = aggregated_data_dict[station['id']]['day']
            p['traffic_month'] = aggregated_data_dict[station['id']]['month']
            p['traffic_quarter'] = aggregated_data_dict[station['id']]['quarter']
            p['traffic_week'] = aggregated_data_dict[station['id']]['week']

            p['id'] = station['id']
            p['label'] = station['name']
            p['isTransfer'] = False
            p['line'] = int(station['line'])

            if p['line'] == 1: ends['A'].append(p)
            if p['line'] == 2: ends['B'].append(p)
            if p['line'] == 3: ends['C'].append(p)

        # 返回查询结果
        return jsonify({
            'success': True,
            'message': message,
            'array': ends
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500
