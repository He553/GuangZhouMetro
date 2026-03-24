# 该测试脚本用于测试提取出单站点数据整合为不同维度
import csv

from Link import *

session = connect_to_database()

station_id = 'ST116'    # 广州东站

sql = text("""
            SELECT *
            FROM tra
            WHERE id = :id
        """)

result = session.execute(sql, {
    'id': station_id,
})

data = result.fetchall()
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

print(aggregate_traffic_data(hour=8, day=8, month=9, quarter=2, data=data))
