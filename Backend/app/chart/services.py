from sqlalchemy import text
from datetime import date, timedelta


def aggregate_traffic_for_id(id, hour, day, month, quarter, session):
    """
    为指定站点ID聚合交通流量数据
    :param id: 站点ID
    :param hour: 小时
    :param day: 日
    :param month: 月份
    :param quarter: 季度 (1-4)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, aggregated_data: dict or None)
    """
    try:
        # 获取该站点的所有流量数据
        sql = text("""
            SELECT *
            FROM tra
            WHERE id = :id
        """)
        result = session.execute(sql, {'id': id})
        data = result.fetchall()

        if not data:
            return False, "No traffic data found for this station", None

        # 初始化聚合结果
        aggregated_data = {
            'hour': {},
            'day': {},
            'week': 0,
            'month': {},
            'quarter': {},
        }

        # 处理跨周的逻辑
        start_date = date(date.today().year, month, day)  # 使用当前年份作为参考
        end_date = start_date + timedelta(days=6)

        for record in data:
            record_id, traffic, record_year, record_month, record_day, record_hour = record

            # 聚合小时数据
            if record_day == day and record_month == month:
                if record_hour in list(aggregated_data['hour'].keys()):
                    aggregated_data['hour'][record_hour] += traffic
                else:
                    aggregated_data['hour'][record_hour] = traffic

            # 聚合日数据
            if record_month == month:
                if record_day in list(aggregated_data['day'].keys()):
                    aggregated_data['day'][record_day] += traffic
                else:
                    aggregated_data['day'][record_day] = traffic

            # 聚合周数据
            record_date = date(record_year, record_month, record_day)
            if start_date <= record_date <= end_date:
                aggregated_data['week'] += traffic

            # 聚合月数据
            if record_month in list(aggregated_data['month'].keys()):
                aggregated_data['month'][record_month] += traffic
            else:
                aggregated_data['month'][record_month] = traffic

            # 聚合季度数据
            record_quarter = (record_month - 1) // 3 + 1
            if record_quarter in list(aggregated_data['quarter'].keys()):
                aggregated_data['quarter'][record_quarter] += traffic
            else:
                aggregated_data['quarter'][record_quarter] = traffic

        return True, "Aggregated traffic data retrieved successfully", aggregated_data

    except Exception as e:
        session.rollback()
        raise


def get_aggregated_traffic_for_all_stations(hour, day, month, quarter, session):
    """
    获取所有站点的聚合交通流量数据
    :param hour: 小时
    :param day: 日
    :param month: 月份
    :param quarter: 季度 (1-4)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, aggregated_data_dict: dict or None)
    """
    try:
        # 获取所有站点的ID
        sql = text("SELECT id FROM stations")
        result = session.execute(sql)
        ids = [row[0] for row in result.fetchall()]

        aggregated_data_dict = {}
        for id in ids:
            success, message, aggregated_data = aggregate_traffic_for_id(
                id=id,
                hour=hour,
                day=day,
                month=month,
                quarter=quarter,
                session=session
            )
            if success:
                aggregated_data_dict[id] = aggregated_data
            else:
                aggregated_data_dict[id] = {'message': message}

        return True, "Aggregated traffic data retrieved successfully for all stations", aggregated_data_dict

    except Exception as e:
        session.rollback()
        raise


def get_stations_info(session):
    """
    查询 stations 表中所有记录的 id、name、isTransfer 和 line 四列，按行组织成字典返回
    :param session: SQLAlchemy会话对象
    :return: 包含所有站点信息的列表，每个元素是一个字典
    """
    try:
        sql = text("SELECT id, name, line FROM stations")
        result = session.execute(sql)
        columns = result.keys()
        rows = result.fetchall()
        stations_info = [dict(zip(columns, row)) for row in rows]
        return stations_info
    except Exception as e:
        session.rollback()
        raise
