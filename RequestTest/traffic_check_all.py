import requests
import json


def send_traffic_query(post_data=None, url=None):
    """
    发送交通流量查询的POST请求

    参数:
        post_data (dict): 包含查询参数的字典，格式如:
            {
                'id': '站点ID',
                'year': 年份,
                'month': 月份,
                'day': 日,
                'hour': 小时
            }
    """
    # 请求头 (与路由中定义的CORS设置匹配)
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }

    try:
        # 发送POST请求
        response = requests.post(
            url,
            headers=headers,
            data=json.dumps(post_data),
        )

        return response.json()

    except requests.exceptions.RequestException as e:
        print(f"请求失败: {str(e)}")
        return None

ids = ["ST115", "ST113", "ST112", "ST111", "ST110", "ST109", "ST108", "ST107"]
base_url = "http://localhost:5000/traffic"
year = 2025
month = 6
day = 15
hour = 14

# 单个站点查询路由
single_station_routes = [
    "/hour/one",
    "/day/one",
    "/week/one",
    "/month/one",
    "/quarter/one"
]

# 多个站点查询路由
multi_station_routes = [
    "/hour/multi",
    "/day/multi",
    "/week/multi",
    "/month/multi",
    "/quarter/multi"
]

# 所有站点查询路由
all_station_routes = [
    "/hour/all",
    "/day/all",
    "/week/all",
    "/month/all",
    "/quarter/all"
]

# 单个站点查询
for route in single_station_routes:
    for id in ids:
        url = base_url + route
        post_data = {
            "id": id,
            "year": year,
            "month": month,
            "day": day,
            "hour": hour if "hour" in route else None
        }
        if "quarter" in route:
            quarter = (month - 1) // 3 + 1
            post_data = {
                "id": id,
                "year": year,
                "quarter": quarter
            }
        elif "month" in route and "quarter" not in route:
            post_data = {
                "id": id,
                "year": year,
                "month": month
            }

        response = send_traffic_query(post_data=post_data, url=url)
        if response and response.get("success"):
            print(f"路由: {url}, ID: {id}, Count: {response.get('count', 1)}")
        else:
            print(f"路由: {url}, ID: {id}, 请求失败或无数据")

# 多个站点查询
for route in multi_station_routes:
    url = base_url + route
    post_data = {
        "ids": ids,
        "year": year,
        "month": month,
        "day": day,
        "hour": hour if "hour" in route else None
    }
    if "quarter" in route:
        quarter = (month - 1) // 3 + 1
        post_data = {
            "ids": ids,
            "year": year,
            "quarter": quarter
        }
    elif "month" in route and "quarter" not in route:
        post_data = {
            "ids": ids,
            "year": year,
            "month": month
        }

    response = send_traffic_query(post_data=post_data, url=url)
    if response and response.get("success"):
        print(f"路由: {url}, Count: {response.get('count', 0)}")
    else:
        print(f"路由: {url}, 请求失败或无数据")

# 所有站点查询
for route in all_station_routes:
    url = base_url + route
    post_data = {
        "year": year,
        "month": month,
        "day": day,
        "hour": hour if "hour" in route else None
    }
    if "quarter" in route:
        quarter = (month - 1) // 3 + 1
        post_data = {
            "year": year,
            "quarter": quarter
        }
    elif "month" in route and "quarter" not in route:
        post_data = {
            "year": year,
            "month": month
        }

    response = send_traffic_query(post_data=post_data, url=url)
    if response and response.get("success"):
        print(f"路由: {url}, Count: {response.get('count', 0)}")
    else:
        print(f"路由: {url}, 请求失败或无数据")


# 示例使用 (将None替换为您的实际数据)
if __name__ == "__main__":
    # 在这里填入您的POST数据 (保持为None由用户后续补充)
    query_data = None

    """
    示例数据格式 (取消注释使用):
    query_data = {
        "id": "station123",
        "year": 2025,
        "month": 6,
        "day": 15,
        "hour": 14
    }
    """

    # 发送请求

    result = send_traffic_query(post_data={"year": 2025, "month": 2, "day": 15, "hour": 14},
                                url="http://127.0.0.1:5000/traffic/hour/all")
