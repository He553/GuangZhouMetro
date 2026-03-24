from sqlalchemy import text
import json
from ..models.station import Station
from ..models.link import Link


def get_all_stations(session):
    """
    执行Cypher查询获取所有站点数据
    :return: (success: bool, data: list or message: str)
    """

    try:
        # 处理结果
        stations = session.query(Station).all()
        processed_data = []
        for station in stations:
            d = {'id': station.id,
                 'label': station.name,
                 'line': station.line,
                 'x': station.x, 'y': station.y,
                 'isTransfer': station.isTransfer}

            processed_data.append(d)

        return True, processed_data
    except Exception as e:
        return False, str(e)


def get_all_connections(session):

    """
    执行Cypher查询获取所有边（关系）数据
    :return: (success: bool, data: list or message: str)
    """
    try:
        result = session.query(Link).all()
        # 处理结果
        processed_data = []
        for res in result:
            d = {
                'from': res.from_id,
                'to': res.to_id,
                'distance': res.distance_km,
                'line': res.line
            }

            processed_data.append(d)

        return True, processed_data
    except Exception as e:
        return False, str(e)

"""
# 经纬度映射转坐标函数，基准点为体育西路站点的经纬度 --> (0,0)
def process_station_data(latitude, longitude):
    # 基准点：体育中心的经纬度
    base_lat = 23.1344
    base_lon = 113.3321
    # 拟合的线性系数（允许小偏差）
    a = 30877.19  # x轴缩放系数（经度相关）
    b = 20977.01  # y轴缩放系数（纬度相关）
    x = a * (longitude - base_lon)
    y = b * (latitude - base_lat)
    return {'x': round(x), 'y': round(y)}
"""
