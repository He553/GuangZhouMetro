from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import csv
import json

def create_age_graph(session):
    try:
        # 检查名为 'GuangZhou' 的图是否已存在
        result = session.execute(text("""
            SELECT 1 FROM ag_catalog.ag_graph WHERE name = 'GuangZhou'
        """)).scalar()

        # 如果图不存在，则创建该图
        if not result:
            session.execute(text("SELECT * FROM ag_catalog.create_graph('GuangZhou');"))

            session.commit()
            print("AGE图 'GuangZhou' 创建成功")
        else:
            print("AGE图 'GuangZhou' 已存在")
    except Exception as e:
        session.rollback()
        print(f"图创建出错: {e}")
        raise

def check_age_extension(session):
    """
    检查并确保AGE扩展已加载。
    AGE（Apache AGE）是一个用于PostgreSQL的图数据库扩展。
    """
    try:
        # 检查扩展是否已存在
        # 执行SQL查询，从pg_extension表中查找名为 'age' 的扩展
        result = session.execute(text("""
            SELECT 1 FROM pg_extension WHERE extname = 'age'
        """)).scalar()

        # 如果查询结果为空，说明扩展未安装，则创建该扩展
        if not result:
            session.execute(text("CREATE EXTENSION age;"))

        session.execute(text("LOAD 'age';"))    # 加载AGE扩展并设置搜索路径
        session.execute(text("SET search_path = ag_catalog, '$user', public;"))

        session.commit()        # 提交执行
        print("AGE扩展已正确加载")
    except Exception as e:
        session.rollback()      # 出现异常时回滚事务
        print(f"加载AGE扩展失败: {e}")

        raise

def get_node_keys_by_label(session):
    try:
        # 获取所有标签
        get_labels_query = text("""
                SELECT * FROM ag_catalog.cypher('GuangZhou', 
                    $$MATCH (n) RETURN DISTINCT labels(n)$$
                ) AS (labels agtype)
            """)
        labels_result = session.execute(get_labels_query).fetchall()

        keys_by_label = {}
        for row in labels_result:
            label = row[0].replace('["', '').replace('"]', '')
            # 获取该标签下节点的所有键名
            get_keys_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $$MATCH (n:{label}) UNWIND keys(n) AS key RETURN DISTINCT key$$
                    ) AS (key agtype)
                """)
            keys_result = session.execute(get_keys_query).fetchall()
            # 去除键名结果中的 " 符号
            keys = [key[0].replace('"', '') for key in keys_result]
            keys_by_label[label] = keys

        return keys_by_label

    except Exception as e:
        print(f"查询时出错: {e}")
        return {}


def query_stations(station_name, session, hop=2):
    try:
        # 清理站名中的特殊字符
        cleaned_station_name = station_name.replace('"', '').replace("'", "")

        # 首先检查最大可能的跳数
        max_hop_check_query = f"""
            MATCH p=(s:Station {{name: '{cleaned_station_name}'}})-[rel:station_link*1..50]-(t:Station)
            WHERE t.name <> '{cleaned_station_name}'
            RETURN max(length(p)) AS max_hops
        """
        sql_max_hop_check = text(
            f"SELECT * FROM ag_catalog.cypher('GuangZhou', $${max_hop_check_query}$$) AS (max_hops agtype)")
        max_hop_result = session.execute(sql_max_hop_check).fetchone()

        # 确定实际使用的跳数
        actual_hop = hop
        if max_hop_result and max_hop_result[0]:
            max_hops = int(max_hop_result[0])
            if hop > max_hops:
                actual_hop = max_hops

        # 构建兼容AGE的Cypher查询
        cypher_query = f"""
                MATCH p=(s:Station {{name: '{cleaned_station_name}'}})-[rel:station_link*1..{hop}]-(t:Station)
                WHERE t.name <> '{cleaned_station_name}'
                WITH t, p, length(p) AS hops
                // 获取路径中的最后一个关系(连接t站点的关系)
                WITH t, hops, relationships(p)[-1] AS last_rel
                // 获取前一个站点
                WITH t, hops,
                     CASE WHEN hops > 1 
                          THEN startNode(last_rel).name 
                          ELSE '{cleaned_station_name}' END AS pre_station,
                     // 确保边的方向正确：source总是更靠近起始节点
                     CASE 
                         WHEN startNode(last_rel).name = t.name THEN
                             {{
                                 source: endNode(last_rel).name,
                                 target: t.name,
                                 distance_km: last_rel.distance_km,
                                 time_min: last_rel.time_min
                             }}
                         ELSE
                             {{
                                 source: startNode(last_rel).name,
                                 target: t.name,
                                 distance_km: last_rel.distance_km,
                                 time_min: last_rel.time_min
                             }}
                     END AS connecting_edge
                RETURN 
                    REPLACE(REPLACE(t.name, '"', ''), "'", '') AS target_station_name,
                    t.station_id AS station_id,
                    hops,
                    REPLACE(REPLACE(pre_station, '"', ''), "'", '') AS pre_station,
                    {{
                        source: REPLACE(REPLACE(connecting_edge.source, '"', ''), "'", ''),
                        target: REPLACE(REPLACE(connecting_edge.target, '"', ''), "'", ''),
                        distance_km: connecting_edge.distance_km,
                        time_min: connecting_edge.time_min
                    }} AS connecting_edge
                ORDER BY hops, REPLACE(REPLACE(t.name, '"', ''), "'", '')
            """

        # 执行查询
        sql_query_text = f"SELECT * FROM ag_catalog.cypher('GuangZhou', $${cypher_query}$$) AS (target_station_name agtype, station_id agtype, hops agtype, pre_station agtype, connecting_edge agtype)"
        sql_query = text(sql_query_text)
        results = session.execute(sql_query).fetchall()

        # 处理结果
        station_data = []
        for row in results:
            target_station_name = row[0].strip('"') if row[0] else None
            station_id = row[1].strip('"') if row[1] else None
            hops = int(row[2])  # 转换跳数为整数
            pre_station = row[3].strip('"') if row[3] else None
            connecting_edge = row[4]

            if connecting_edge:
                try:
                    connecting_edge = json.loads(str(connecting_edge))
                except json.JSONDecodeError:
                    connecting_edge = None

            station_data.append({
                'target_station_name': target_station_name,
                'station_id': station_id,
                'hops': hops,
                'pre_station': pre_station,
                'connecting_edge': connecting_edge
            })

        return station_data

    except Exception as e:
        print(f"查询过程中出现错误: {e}")
        return []


def query_place(station_name, session):
    try:
        # 清理站名中的特殊字符
        cleaned_station_name = station_name.replace('"', '').replace("'", "")

        # 构建Cypher查询 - 仅查询直接连接的Place节点
        cypher_query = f"""
                MATCH (s:Station {{name: '{cleaned_station_name}'}})-[r:distance]->(p:Place)
                RETURN 
                    p.name AS place_name,
                    p.place_id AS place_id,
                    r.distance_km AS distance_km,
                    r.time_min AS time_min
                ORDER BY p.name
            """

        # 执行查询
        sql_query_text = f"SELECT * FROM ag_catalog.cypher('GuangZhou', $${cypher_query}$$) AS (place_name agtype, place_id agtype, distance_km agtype, time_min agtype)"
        sql_query = text(sql_query_text)
        results = session.execute(sql_query).fetchall()

        # 处理结果
        place_data = []
        for row in results:
            place_data.append({
                'place_name': row[0].strip('"'),
                'place_id': row[1].strip('"'),
                'distance_km': float(row[2]) if row[2] else None,
                'time_min': float(row[3]) if row[3] else None
            })

        return place_data

    except Exception as e:
        print(f"查询过程中出现错误: {e}")
        return []


def query_foodshop(station_name, session):
    try:
        # 清理站名中的特殊字符
        cleaned_station_name = station_name.replace('"', '').replace("'", "")

        # 构建Cypher查询 - 仅查询直接连接的FoodShop节点
        cypher_query = f"""
                MATCH (s:Station {{name: '{cleaned_station_name}'}})-[r:food]->(f:FoodShop)
                RETURN 
                    f.name AS shop_name,
                    f.place_id AS place_id
                ORDER BY f.name
            """

        # 执行查询
        sql_query_text = f"SELECT * FROM ag_catalog.cypher('GuangZhou', $${cypher_query}$$) AS (shop_name agtype, place_id agtype)"
        sql_query = text(sql_query_text)
        results = session.execute(sql_query).fetchall()

        # 处理结果
        food_shops = []
        for row in results:
            food_shops.append({
                'shop_name': row[0].strip('"'),
                'place_id': row[1].strip('"')
            })

        return food_shops

    except Exception as e:
        print(f"查询过程中出现错误: {e}")
        return []
