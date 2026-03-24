from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text


def connect_to_database():
    try:
        # 创建数据库引擎
        engine = create_engine(
            "postgresql+psycopg2://dirk:231018@10.23.80.3:5432/metro"
        )
        # 创建会话工厂
        Session = sessionmaker(bind=engine)
        # 创建会话
        session = Session()


        print("Connected to the database and executed AGE setup commands.")
        return session
    except Exception as e:
        print("Error while connecting to PostgreSQL or executing AGE setup commands", e)
        return None


from typing import List, Dict
from datetime import datetime, timedelta
from collections import defaultdict


def aggregate_traffic_data(hour, day, month, quarter, data):
    # 初始化结果字典
    result = {
        'hour': 0,
        'day': 0,
        'week': 0,
        'month': 0,
        'quarter': 0
    }

    # 解析数据
    for record in data:
        record_id, traffic, record_year, record_month, record_day, record_hour = record

        # 聚合小时数据
        if record_day == day and record_month == month and record_hour == hour:
            result['hour'] = traffic

        # 聚合日数据
        if record_day == day and record_month == month:
            result['day'] += traffic

        # 聚合周数据（当前日往后7天，不考虑年份）
        start_day = day
        end_day = day + 6
        current_month = month

        # 处理跨月情况（简单处理，不考虑不同月份的天数差异）
        if end_day > 31:  # 假设每月最多31天
            end_day -= 31
            next_month = current_month + 1 if current_month < 12 else 1
            if (record_month == current_month and record_day >= start_day) or \
                    (record_month == next_month and record_day <= end_day):
                result['week'] += traffic
        else:
            if record_month == current_month and start_day <= record_day <= end_day:
                result['week'] += traffic

        # 聚合月数据
        if record_month == month:
            result['month'] += traffic

        # 聚合季度数据
        record_quarter = (record_month - 1) // 3 + 1
        if record_quarter == quarter:
            result['quarter'] += traffic

    return result
