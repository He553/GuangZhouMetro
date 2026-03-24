import random
import csv
from datetime import datetime, timedelta

# 定义站点性质系数
station_properties = {
    # 换乘站 (系数1.5-2.0)
    "ST113": 1.8,  # 杨箕
    "ST109": 2.0,  # 公园前
    "ST216": 1.8,  # 广州火车站
    "ST212": 1.7,  # 海珠广场
    "ST209": 1.6,  # 昌岗
    "ST312": 1.7,  # 车陂南
    "ST307": 2.0,  # 珠江新城
    "ST224": 1.8,  # 嘉禾望岗
    "ST201": 1.7,  # 广州南站
    "ST301": 1.6,  # 天河客运站

    # 热门景点站 (系数1.3-1.6)
    "ST111": 1.5,  # 烈士陵园
    "ST110": 1.3,  # 农讲所
    "ST107": 1.4,  # 陈家祠
    "ST215": 1.4,  # 越秀公园
    "ST214": 1.3,  # 纪念堂
    "ST320": 1.5,  # 南海神庙

    # 郊区站 (系数0.7-1.0)
    "ST101": 0.8,  # 西朗
    "ST102": 0.8,  # 坑口
    "ST103": 0.8,  # 花地湾
    "ST203": 0.7,  # 会江
    "ST204": 0.7,  # 南浦
    "ST205": 0.8,  # 洛溪
    "ST322": 0.7,  # 南岗
    "ST323": 0.7,  # 沙村
    "ST324": 0.8,  # 白江
    "ST325": 0.8,  # 新塘
    "ST319": 0.7,  # 双岗
    "ST318": 0.8,  # 裕丰围
    "ST317": 0.8,  # 下沙
    "ST316": 0.9,  # 大沙地
}

# 默认站点系数 (普通市区站)
DEFAULT_PROPERTY = 1.1

# 时间系数 (高峰期)
peak_hours = {
    # 深夜时段 (0:00-5:59) - 极低客流，不生产
    0: 0.3, 1: 0.2, 2: 0.1, 3: 0.1, 4: 0.2, 5: 0.4,

    # 早间营业开始 (6:00-6:59) - 开始上升
    6: 0.8,

    # 早高峰 (7:00-8:59)
    7: 2.2, 8: 2.5,

    # 上午平峰 (9:00-10:59)
    9: 1.2, 10: 1.1,

    # 午高峰 (11:00-13:59)
    11: 1.8, 12: 2.0, 13: 1.8,

    # 下午平峰 (14:00-16:59)
    14: 1.2, 15: 1.1, 16: 1.2,

    # 晚高峰 (17:00-20:59)
    17: 2.0, 18: 2.5, 19: 2.2, 20: 1.8,

    # 晚间平峰 (21:00-21:59)
    21: 1.0,

    # 小高峰 (22:00-23:59)
    22: 1.5, 23: 1.3
}

# 节假日系数
holidays = {
    # 元旦
    "250101": 1.5,

    # 春节
    "250128": 1.8,  # 除夕
    "250129": 2.0,  # 初一
    "250130": 2.0,  # 初二
    "250131": 1.8,  # 初三
    "250201": 1.8,  # 初四
    "250202": 1.8,  # 初五
    "250203": 1.8,  # 初六

    # 元宵节 (非法定假日，但人流量会增加)
    "250208": 1.4,

    # 清明节
    "250404": 1.8,
    "250405": 1.8,
    "250406": 1.8,

    # 劳动节
    "250501": 1.8,
    "250502": 1.8,
    "250503": 1.8,
    "250504": 1.8,
    "250505": 1.8,

    # 端午节
    "250910": 1.8,
    "250911": 1.8,
    "250912": 1.8,

    # 中秋节
    "250915": 1.8,
    "250916": 1.8,
    "250917": 1.8,

    # 国庆节
    "251001": 2.0,
    "251002": 2.0,
    "251003": 2.0,
    "251004": 2.0,
    "251005": 2.0,
    "251006": 2.0,
    "251007": 2.0,

    # 西方节日 (系数略低，因为在中国影响较小)
    "250214": 1.3,  # 情人节
    "250331": 1.2,  # 复活节
    "250512": 1.2,  # 母亲节 (5月第二个周日)
    "250616": 1.2,  # 父亲节 (6月第三个周日)
    "251231": 1.4,  # 跨年夜
    "251224": 1.3,  # 平安夜
    "251225": 1.4,  # 圣诞节

    # 其他中国传统节日 (非法定假日)
    "250311": 1.2,  # 龙抬头
    "250604": 1.2,  # 端午节前
    "251102": 1.2,  # 寒衣节
    "251221": 1.3,  # 冬至

    # 购物节
    "250618": 1.5,  # 618购物节
    "251111": 1.6,  # 双十一
    "251212": 1.5,  # 双十二
}

# 周末系数
WEEKEND_COEFFICIENT = 1.5

BASE_TRAFFIC = 20000


def simulate_traffic(station_id, hour, date):
    """
    模拟地铁站点人流量

    参数:
        station_id: 站点ID (如 "ST325")
        hour: 小时 (0-23)
        date: 日期 (格式 "250405" 表示25年4月5日)

    返回:
        (station_id, traffic, date, hour) 的元组
    """
    # 1. 获取站点系数
    property_coeff = station_properties.get(station_id, DEFAULT_PROPERTY)

    # 2. 获取时间系数
    time_coeff = peak_hours.get(hour, 1.0)

    # 3. 获取节假日/周末系数
    try:
        date_obj = datetime.strptime(date, "%y%m%d")
        is_weekend = date_obj.weekday() >= 5  # 5和6是周六周日

        if date in holidays:
            holiday_coeff = holidays[date]
        elif is_weekend:
            holiday_coeff = WEEKEND_COEFFICIENT
        else:
            holiday_coeff = 1.0
    except ValueError:
        holiday_coeff = 1.0  # 如果日期格式错误，使用默认值

    # 4. 计算随机波动 (0.9-1.1)
    random_coeff = random.uniform(0.9, 1.1)

    # 5. 计算总人流量
    traffic = int(BASE_TRAFFIC * property_coeff * time_coeff * holiday_coeff * random_coeff)

    # 解析日期为年、月、日
    year = int(date[:2]) + 2000  # 假设"25"表示2025
    month = int(date[2:4])
    day = int(date[4:6])
    return station_id, traffic, year, month, day, hour


def generate_monthly_traffic_data(start_month, end_month, stations, output_prefix="traffic_"):
    """
    生成指定月份范围内的地铁人流量数据，按月保存为CSV文件

    参数:
        start_month: 开始月份 (1-12)
        end_month: 结束月份 (1-12)
        stations: 站点ID列表
        output_prefix: 输出文件前缀
    """
    for month in range(start_month, end_month + 1):
        filename = f"{output_prefix}2025{month:02d}.csv"

        with open(f"..\\datas\\{filename}", mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['id', 'traffic', 'year', 'month', 'day', 'hour'])

            # 计算该月的天数
            if month == 12:
                next_month = 1
                next_year = 2026
            else:
                next_month = month + 1
                next_year = 2025

            current_date = datetime(2025, month, 1)
            end_date = datetime(next_year, next_month, 1)

            # 遍历该月每一天
            while current_date < end_date:
                date_str = current_date.strftime("%y%m%d")

                # 遍历全天24小时
                for hour in range(6, 24):
                    # 遍历所有站点
                    for station in stations:
                        data = simulate_traffic(station, hour, date_str)
                        writer.writerow(data)

                current_date += timedelta(days=1)

        print(f"已生成 {filename}")


# 示例使用
if __name__ == "__main__":
    # 示例调用
    """
    result = simulate_traffic("ST109", 13, "250501")
    print(result)  # 输出: ('ST325', 25486, '250405', 13)
    """

    # 生成CSV文件的示例
    """
    def generate_traffic_csv(filename, stations, hours, dates):
        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['id', 'traffic', 'timestamp_day', 'timestamp_hour'])

            for date in dates:
                for hour in hours:
                    for station in stations:
                        data = simulate_traffic(station, hour, date)
                        writer.writerow(data)
    

    # 示例csv数据生成
    stations = ["ST109", "ST325", "ST216"]  # 示例站点
    hours = [8, 13, 19]  # 示例小时
    dates = ["250405", "250406", "250407"]  # 示例日期

    generate_traffic_csv("traffic_data.csv", stations, hours, dates)
    """

    all_stations = [
        "ST116", "ST115", "ST113", "ST112", "ST111", "ST110", "ST109", "ST108", "ST107", "ST106",
        "ST105", "ST104", "ST103", "ST102", "ST101", "ST224", "ST219", "ST218", "ST217", "ST216",
        "ST215", "ST214", "ST212", "ST211", "ST210", "ST209", "ST208", "ST207", "ST206", "ST205",
        "ST204", "ST203", "ST202", "ST201", "ST301", "ST302", "ST303", "ST304", "ST305", "ST307",
        "ST308", "ST309", "ST310", "ST311", "ST312", "ST313", "ST314", "ST315", "ST316", "ST317",
        "ST318", "ST319", "ST320", "ST321", "ST322", "ST323", "ST324", "ST325"
    ]

    # 生成1-6月数据
    generate_monthly_traffic_data(1, 6, all_stations)

