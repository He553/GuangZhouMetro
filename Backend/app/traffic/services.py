from calendar import monthrange
from datetime import date, timedelta
from sqlalchemy import text
# import json
from ..models.traffic import Traffic


def get_hour_traffic(id, year, month, day, hour, session):
    """
    查询与(id, year, month, day, hour)完全匹配的交通流量数据
    :param id: 站点ID
    :param year: 年份
    :param month: 月份
    :param day: 日
    :param hour: 小时
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: Traffic or None)
    """
    try:
        # 简要使用Traffic数据模型查询
        traffic_data = session.query(Traffic).filter(
            Traffic.id == id,
            Traffic.year == year,
            Traffic.month == month,
            Traffic.day == day,
            Traffic.hour == hour
        ).first()

        if not traffic_data:
            return False, "No matching traffic data found", None

        return True, "Traffic data retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise  # 重新抛出异常，由路由层处理


def get_week_traffic(id, year, month, day, session):
    """
    查询与(id, year, month, day)匹配的一周交通流量数据
    :param id: 站点ID
    :param year: 年份
    :param month: 月份
    :param day: 日 (作为周的起始参考点)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        # 这里假设Traffic模型有日期字段，实际实现可能需要根据数据库结构调整

        """
        traffic_data = session.query(Traffic).filter(
            Traffic.id == id,
            Traffic.year == year,
            Traffic.month == month,
            Traffic.day >= day,
            Traffic.day < day + 7
        ).all()
        """

        # 假设输入的年月日是有效的
        start_date = date(year, month, day)
        end_date = start_date + timedelta(days=6)

        # 检查是否跨月
        if start_date.month == end_date.month:
            # 不跨月的情况，使用原始查询
            sql = text("""
                SELECT *
                FROM tra
                WHERE id = :id
                  AND year = :year
                  AND month = :month
                  AND day >= :day
                  AND day <= :end_day
            """)
            params = {
                'id': id,
                'year': year,
                'month': month,
                'day': day,
                'end_day': end_date.day
            }
        else:
            # 跨月的情况，需要拆分为两个查询条件
            # 第一部分：当前月的剩余天数
            last_day_of_month = monthrange(year, month)[1]

            # 第二部分：下个月的天数
            next_month = month + 1 if month < 12 else 1
            next_year = year if month < 12 else year + 1

            sql = text("""
                SELECT *
                FROM tra
                WHERE id = :id
                  AND (
                      -- 当前月的部分
                      (year = :year AND month = :month AND day >= :day AND day <= :last_day_of_month)
                      OR
                      -- 下个月的部分
                      (year = :next_year AND month = :next_month AND day >= 1 AND day <= :end_day)
                  )
            """)
            params = {
                'id': id,
                'year': year,
                'month': month,
                'day': day,
                'last_day_of_month': last_day_of_month,
                'next_year': next_year,
                'next_month': next_month,
                'end_day': end_date.day
            }

        # 执行 SQL 语句并传入参数
        result = session.execute(sql, params)

        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for the week", None

        return True, "Weekly traffic data retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_month_traffic(id, year, month, session):
    """
    查询与(id, year, month)匹配的一个月交通流量数据
    :param id: 站点ID
    :param year: 年份
    :param month: 月份
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        sql = text("""
            SELECT *
            FROM tra
            WHERE id = :id
              AND year = :year
              AND month = :month
        """)

        # 执行 SQL 语句并传入参数
        result = session.execute(sql, {
            'id': id,
            'year': year,
            'month': month
        })

        # 获取查询结果
        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for the month", None

        return True, "Monthly traffic data retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_quarter_traffic(id, year, quarter, session):
    """
    查询与(id, year, quarter)匹配的一个季度交通流量数据
    :param id: 站点ID
    :param year: 年份
    :param quarter: 季度 (1-4)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        # 计算季度对应的月份范围
        start_month = (quarter - 1) * 3 + 1
        end_month = start_month + 2

        # 构建原生 SQL 语句
        sql = text("""
            SELECT *
            FROM tra
            WHERE id = :id
              AND year = :year
              AND month >= :start_month
              AND month <= :end_month
        """)

        # 执行 SQL 语句并传入参数
        result = session.execute(sql, {
            'id': id,
            'year': year,
            'start_month': start_month,
            'end_month': end_month
        })

        # 获取查询结果
        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for the quarter", None

        return True, "Quarterly traffic data retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_day_traffic(id, year, month, day, session):
    """
    查询与(id, year, month, day)匹配的单日交通流量数据
    :param id: 站点ID
    :param year: 年份
    :param month: 月份
    :param day: 日
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        sql = text("""
            SELECT *
            FROM tra
            WHERE id = :id
              AND year = :year
              AND month = :month
              AND day = :day
        """)

        # 执行 SQL 语句并传入参数
        result = session.execute(sql, {
            'id': id,
            'year': year,
            'month': month,
            'day': day
        })

        # 获取查询结果
        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for the day", None

        return True, "Daily traffic data retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_hour_traffic_multi(ids, year, month, day, hour, session):
    """
    查询与(ids, year, month, day, hour)匹配的所有站点的小时交通流量数据
    :param ids: 站点ID列表
    :param year: 年份
    :param month: 月份
    :param day: 日
    :param hour: 小时
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        if not ids:
            return False, "No station IDs provided", None

        sql = text("""
            SELECT *
            FROM tra
            WHERE id IN :ids
              AND year = :year
              AND month = :month
              AND day = :day
              AND hour = :hour
        """)

        result = session.execute(sql, {
            'ids': tuple(ids),
            'year': year,
            'month': month,
            'day': day,
            'hour': hour
        })

        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for any station", None

        return True, "Hourly traffic data for multiple stations retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_day_traffic_multi(ids, year, month, day, session):
    """
    查询与(ids, year, month, day)匹配的所有站点的日交通流量数据
    :param ids: 站点ID列表
    :param year: 年份
    :param month: 月份
    :param day: 日
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        if not ids:
            return False, "No station IDs provided", None

        sql = text("""
            SELECT *
            FROM tra
            WHERE id IN :ids
              AND year = :year
              AND month = :month
              AND day = :day
        """)

        result = session.execute(sql, {
            'ids': tuple(ids),
            'year': year,
            'month': month,
            'day': day
        })

        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for any station on this day", None

        return True, "Daily traffic data for multiple stations retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_week_traffic_multi(ids, year, month, day, session):
    """
    查询与(ids, year, month, day)匹配的所有站点的一周交通流量数据
    :param ids: 站点ID列表
    :param year: 年份
    :param month: 月份
    :param day: 日 (作为周的起始参考点)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        if not ids:
            return False, "No station IDs provided", None

        start_date = date(year, month, day)
        end_date = start_date + timedelta(days=6)

        if start_date.month == end_date.month:
            sql = text("""
                SELECT *
                FROM tra
                WHERE id IN :ids
                  AND year = :year
                  AND month = :month
                  AND day >= :day
                  AND day <= :end_day
            """)
            params = {
                'ids': tuple(ids),
                'year': year,
                'month': month,
                'day': day,
                'end_day': end_date.day
            }
        else:
            last_day_of_month = monthrange(year, month)[1]
            next_month = month + 1 if month < 12 else 1
            next_year = year if month < 12 else year + 1

            sql = text("""
                SELECT *
                FROM tra
                WHERE id IN :ids
                  AND (
                      (year = :year AND month = :month AND day >= :day AND day <= :last_day_of_month)
                      OR
                      (year = :next_year AND month = :next_month AND day >= 1 AND day <= :end_day)
                  )
            """)
            params = {
                'ids': tuple(ids),
                'year': year,
                'month': month,
                'day': day,
                'last_day_of_month': last_day_of_month,
                'next_year': next_year,
                'next_month': next_month,
                'end_day': end_date.day
            }

        result = session.execute(sql, params)
        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for any station during this week", None

        return True, "Weekly traffic data for multiple stations retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_month_traffic_multi(ids, year, month, session):
    """
    查询与(ids, year, month)匹配的所有站点的一个月交通流量数据
    :param ids: 站点ID列表
    :param year: 年份
    :param month: 月份
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        if not ids:
            return False, "No station IDs provided", None

        sql = text("""
            SELECT *
            FROM tra
            WHERE id IN :ids
              AND year = :year
              AND month = :month
        """)

        result = session.execute(sql, {
            'ids': tuple(ids),
            'year': year,
            'month': month
        })

        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for any station during this month", None

        return True, "Monthly traffic data for multiple stations retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_quarter_traffic_multi(ids, year, quarter, session):
    """
    查询与(ids, year, quarter)匹配的所有站点的一个季度交通流量数据
    :param ids: 站点ID列表
    :param year: 年份
    :param quarter: 季度 (1-4)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        if not ids:
            return False, "No station IDs provided", None

        start_month = (quarter - 1) * 3 + 1
        end_month = start_month + 2

        sql = text("""
            SELECT *
            FROM tra
            WHERE id IN :ids
              AND year = :year
              AND month >= :start_month
              AND month <= :end_month
        """)

        result = session.execute(sql, {
            'ids': tuple(ids),
            'year': year,
            'start_month': start_month,
            'end_month': end_month
        })

        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for any station during this quarter", None

        return True, "Quarterly traffic data for multiple stations retrieved successfully", traffic_data
    except Exception as e:
        session.rollback()
        raise


def get_hour_traffic_all(year, month, day, hour, session):
    try:
        sql = text("SELECT id FROM stations;")
        result = session.execute(sql)
        traffic_data = result.fetchall()

        if not traffic_data:
            return False, "No matching traffic data found for any station during this hour", None
        else:
            ids = []
            for st in traffic_data:
                ids.append(st[0])
            traffic_datas = get_hour_traffic_multi(ids, year, month, day, hour, session)

            return traffic_datas[0], traffic_datas[1], traffic_datas[2]

    except Exception as e:
        session.rollback()
        raise


def get_day_traffic_all(year, month, day, session):
    """
    查询所有站点指定日期的交通流量数据
    :param year: 年份
    :param month: 月份
    :param day: 日
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        sql = text("SELECT id FROM stations;")
        result = session.execute(sql)
        station_data = result.fetchall()

        if not station_data:
            return False, "No stations found", None

        ids = [station[0] for station in station_data]
        return get_day_traffic_multi(ids, year, month, day, session)

    except Exception as e:
        session.rollback()
        raise


def get_week_traffic_all(year, month, day, session):
    """
    查询所有站点指定周(从指定日期开始的7天)的交通流量数据
    :param year: 年份
    :param month: 月份
    :param day: 日 (作为周的起始参考点)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        sql = text("SELECT id FROM stations;")
        result = session.execute(sql)
        station_data = result.fetchall()

        if not station_data:
            return False, "No stations found", None

        ids = [station[0] for station in station_data]
        return get_week_traffic_multi(ids, year, month, day, session)

    except Exception as e:
        session.rollback()
        raise


def get_month_traffic_all(year, month, session):
    """
    查询所有站点指定月份的交通流量数据
    :param year: 年份
    :param month: 月份
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        sql = text("SELECT id FROM stations;")
        result = session.execute(sql)
        station_data = result.fetchall()

        if not station_data:
            return False, "No stations found", None

        ids = [station[0] for station in station_data]
        return get_month_traffic_multi(ids, year, month, session)

    except Exception as e:
        session.rollback()
        raise


def get_quarter_traffic_all(year, quarter, session):
    """
    查询所有站点指定季度的交通流量数据
    :param year: 年份
    :param quarter: 季度 (1-4)
    :param session: SQLAlchemy会话对象
    :return: (success: bool, message: str, traffic_data: list[Traffic] or None)
    """
    try:
        sql = text("SELECT id FROM stations;")
        result = session.execute(sql)
        station_data = result.fetchall()

        if not station_data:
            return False, "No stations found", None

        ids = [station[0] for station in station_data]
        return get_quarter_traffic_multi(ids, year, quarter, session)

    except Exception as e:
        session.rollback()
        raise
