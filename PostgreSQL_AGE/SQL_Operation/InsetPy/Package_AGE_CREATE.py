from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import csv

def insert_nodes_from_csv_station(path, session):        # 插入地铁站节点
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)      # 创建csv字典读取数据
            for row in reader:
                # opening_date = datetime.strptime(row['opening_date'], '%Y-%m-%d')   # 修改日期字符串格式保证AGE兼容

                # 构建检查同名地铁站是否存在的 Cypher 查询
                check_query = f"""
                    MATCH (s:Station {{name: '{row["station_name"]}'}})
                    RETURN s
                """

                # 构造 SQL 查询以执行检查操作
                check_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_query}$$
                    ) AS (s agtype)
                """)

                check_result = session.execute(check_sql_query).fetchall()

                if check_result:
                    print(f"提醒：地铁站 {row['station_name']} 已存在，不进行插入操作。")
                else:
                    # print(f"{type(opening_date)}")
                    # 构建Cypher查询
                    cypher_query = f"""
                        CREATE (s:Station {{
                            station_id: '{row["station_id"]}',
                            name: '{row["station_name"]}',
                            line: [{row["line_number"]}],
                            latitude: {row["latitude"]},
                            longitude: {row["longitude"]},
                            opening_date: {row["opening_date"]},
                            is_transfer: {str(row["is_transfer_station"]).lower()}
                        }})
                        RETURN s
                    """

                    # 构造SQL查询
                    query = text(f"""
                                SELECT * FROM ag_catalog.cypher('GuangZhou', 
                                    $${cypher_query}$$
                                ) AS (s agtype)
                            """)
                    result = session.execute(query).fetchall()

                    session.commit()
                    print(f"成功插入站点: {row['station_name']}")

    except Exception as e:
        session.rollback()
        print(f"插入节点时出错: {e}")


def insert_nodes_from_csv_attraction(path, session):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # 构建检查同名景点是否存在的 Cypher 查询
                check_query = f"""
                    MATCH (p:Place {{name: '{row["name"]}'}})
                    RETURN p
                """

                # 构造 SQL 查询以执行检查操作
                check_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_query}$$
                    ) AS (p agtype)
                """)

                check_result = session.execute(check_sql_query).fetchall()

                if check_result:
                    print(f"提醒：地点 {row['name']} 已存在，不进行插入操作。")
                else:
                    # 构建 Cypher 查询
                    cypher_query = f"""
                        CREATE (p:Place {{
                            place_id: '{row["place_id"]}',
                            name: '{row["name"]}',
                            category: '{row["category"]}',
                            address: '{row["address"]}',
                            latitude: {row["latitude"]},
                            longitude: {row["longitude"]},
                            nearest_station: '{row["nearest_station"]}',
                            walking_distance: {row["walking_distance"]},
                            need_transportation: {str(row["need_transportation"]).lower()}
                        }})
                        RETURN p
                    """

                    # 构造 SQL 查询
                    query = text(f"""
                        SELECT * FROM ag_catalog.cypher('GuangZhou', 
                            $${cypher_query}$$
                        ) AS (p agtype)
                    """)
                    result = session.execute(query).fetchall()

                    session.commit()
                    print(f"成功插入地点: {row['name']}")

    except Exception as e:
        session.rollback()
        print(f"插入节点时出错: {e}")


def create_edges_from_csv(path, session):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # 构建检查 Station 节点是否存在的 Cypher 查询，去除可能的引号
                check_station_query = f"""
                    MATCH (s:Station)
                    WHERE REPLACE(REPLACE(s.name, '"', ''), "'", '') = '{row["nearby_station"].replace('"', '').replace("'", "")}'
                    RETURN s
                """

                # 构造 SQL 查询以执行检查操作
                check_station_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_station_query}$$
                    ) AS (s agtype)
                """)

                check_station_result = session.execute(check_station_sql_query).fetchall()

                if not check_station_result:
                    print(f"提醒：名为 {row['nearby_station']} 的 Station 节点不存在，不进行边插入操作。")
                    continue

                # 构建检查边是否存在的 Cypher 查询
                check_edge_query = f"""
                    MATCH (s:Station {{name: '{row["nearby_station"]}'}})-[d:distance]->(p:Place {{name: '{row["name"]}'}})
                    RETURN d
                """

                # 构造 SQL 查询以执行检查操作
                check_edge_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_edge_query}$$
                    ) AS (d agtype)
                """)

                check_edge_result = session.execute(check_edge_sql_query).fetchall()

                if check_edge_result:
                    print(f"提醒：从 {row['nearby_station']} 到 {row['name']} 的 distance 边已存在，不进行插入操作。")
                else:
                    # 构建创建边的 Cypher 查询
                    create_edge_query = f"""
                        MATCH (s:Station {{name: '{row["nearby_station"]}'}}), (p:Place {{name: '{row["name"]}'}})
                        CREATE (s)-[d:distance {{distance_km: {row["distance_km"]}, walkable: {str(row["walkable"]).lower()} }}]->(p)
                        RETURN d
                    """

                    # 构造 SQL 查询以执行创建边操作
                    create_edge_sql_query = text(f"""
                        SELECT * FROM ag_catalog.cypher('GuangZhou', 
                            $${create_edge_query}$$
                        ) AS (d agtype)
                    """)

                    result = session.execute(create_edge_sql_query).fetchall()
                    session.commit()
                    print(f"成功创建从 {row['nearby_station']} 到 {row['name']} 的 distance 边。")

    except Exception as e:
        session.rollback()
        print(f"插入边时出错: {e}")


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


def insert_nodes_from_csv_foodshop(path, session):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # 构建检查同名店铺是否存在的 Cypher 查询
                check_query = f"""
                    MATCH (f:FoodShop {{name: '{row["name"]}'}})
                    RETURN f
                """

                # 构造 SQL 查询以执行检查操作
                check_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_query}$$
                    ) AS (f agtype)
                """)

                check_result = session.execute(check_sql_query).fetchall()

                if check_result:
                    print(f"提醒：店铺 {row['name']} 已存在，不进行插入操作。")
                else:
                    # 构建 Cypher 查询
                    cypher_query = f"""
                        CREATE (f:FoodShop {{
                            place_id: '{row["place_id"]}',
                            name: '{row["name"]}',
                            cuisine_type: '{row["cuisine_type"]}',
                            price_range: '{row["price_range"]}',
                            open_hours: '{row["open_hours"]}',
                            nearest_station: '{row["nearest_station"]}'
                        }})
                        RETURN f
                    """

                    # 构造 SQL 查询
                    query = text(f"""
                        SELECT * FROM ag_catalog.cypher('GuangZhou', 
                            $${cypher_query}$$
                        ) AS (f agtype)
                    """)
                    result = session.execute(query).fetchall()

                    session.commit()
                    print(f"成功插入店铺: {row['name']}")

    except Exception as e:
        session.rollback()
        print(f"插入节点时出错: {e}")


def create_edges_from_csv_food(path, session):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # 构建检查 Station 节点是否存在的 Cypher 查询，去除可能的引号
                check_station_query = f"""
                    MATCH (s:Station)
                    WHERE REPLACE(REPLACE(s.name, '"', ''), "'", '') = '{row["nearest_station"].replace('"', '').replace("'", "")}'
                    RETURN s
                """

                # 构造 SQL 查询以执行检查操作
                check_station_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_station_query}$$
                    ) AS (s agtype)
                """)

                check_station_result = session.execute(check_station_sql_query).fetchall()

                if not check_station_result:
                    print(f"提醒：名为 {row['nearest_station']} 的 Station 节点不存在，不进行边插入操作。")
                    continue

                # 构建检查 FoodShop 节点是否存在的 Cypher 查询
                check_foodshop_query = f"""
                    MATCH (f:FoodShop {{name: '{row["name"]}'}})
                    RETURN f
                """

                # 构造 SQL 查询以执行检查操作
                check_foodshop_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_foodshop_query}$$
                    ) AS (f agtype)
                """)

                check_foodshop_result = session.execute(check_foodshop_sql_query).fetchall()

                if not check_foodshop_result:
                    print(f"提醒：名为 {row['name']} 的 FoodShop 节点不存在，不进行边插入操作。")
                    continue

                # 构建检查边是否存在的 Cypher 查询
                check_edge_query = f"""
                    MATCH (s:Station {{name: '{row["nearest_station"]}'}})-[f:food]->(fsh:FoodShop {{name: '{row["name"]}'}})
                    RETURN f
                """

                # 构造 SQL 查询以执行检查操作
                check_edge_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_edge_query}$$
                    ) AS (f agtype)
                """)

                check_edge_result = session.execute(check_edge_sql_query).fetchall()

                if check_edge_result:
                    print(f"提醒：从 {row['nearest_station']} 到 {row['name']} 的 food 边已存在，不进行插入操作。")
                else:
                    # 构建创建边的 Cypher 查询
                    create_edge_query = f"""
                        MATCH (s:Station {{name: '{row["nearest_station"]}'}}), (fsh:FoodShop {{name: '{row["name"]}'}})
                        CREATE (s)-[f:food]->(fsh)
                        RETURN f
                    """

                    # 构造 SQL 查询以执行创建边操作
                    create_edge_sql_query = text(f"""
                        SELECT * FROM ag_catalog.cypher('GuangZhou', 
                            $${create_edge_query}$$
                        ) AS (f agtype)
                    """)

                    result = session.execute(create_edge_sql_query).fetchall()
                    session.commit()
                    print(f"成功创建从 {row['nearest_station']} 到 {row['name']} 的 food 边。")

    except Exception as e:
        session.rollback()
        print(f"插入边时出错: {e}")
        raise


def create_stations_link_edge(path, session):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # 构建检查 Station A 节点是否存在的 Cypher 查询，去除可能的引号
                check_station_a_query = f"""
                    MATCH (s:Station)
                    WHERE REPLACE(REPLACE(s.name, '"', ''), "'", '') = '{row["station_a"].replace('"', '').replace("'", "")}'
                    RETURN s
                """

                # 构造 SQL 查询以执行检查操作
                check_station_a_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_station_a_query}$$
                    ) AS (s agtype)
                """)

                check_station_a_result = session.execute(check_station_a_sql_query).fetchall()

                if not check_station_a_result:
                    print(f"提醒：名为 {row['station_a']} 的 Station 节点不存在，不进行边插入操作。")
                    continue

                # 构建检查 Station B 节点是否存在的 Cypher 查询，去除可能的引号
                check_station_b_query = f"""
                    MATCH (s:Station)
                    WHERE REPLACE(REPLACE(s.name, '"', ''), "'", '') = '{row["station_b"].replace('"', '').replace("'", "")}'
                    RETURN s
                """

                # 构造 SQL 查询以执行检查操作
                check_station_b_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_station_b_query}$$
                    ) AS (s agtype)
                """)

                check_station_b_result = session.execute(check_station_b_sql_query).fetchall()

                if not check_station_b_result:
                    print(f"提醒：名为 {row['station_b']} 的 Station 节点不存在，不进行边插入操作。")
                    continue

                # 构建检查边是否存在的 Cypher 查询
                check_edge_query = f"""
                    MATCH (s1:Station {{name: '{row["station_a"].replace('"', '')}'}})-[d:station_link]->(s2:Station {{name: '{row["station_b"].replace('"', '')}'}})
                    RETURN d
                """

                # 构造 SQL 查询以执行检查操作
                check_edge_sql_query = text(f"""
                    SELECT * FROM ag_catalog.cypher('GuangZhou', 
                        $${check_edge_query}$$
                    ) AS (d agtype)
                """)

                check_edge_result = session.execute(check_edge_sql_query).fetchall()

                if check_edge_result:
                    print(f"提醒：从 {row['station_a']} 到 {row['station_b']} 的 station_link 边已存在，不进行插入操作。")
                else:
                    # 构建创建边的 Cypher 查询
                    create_edge_query = f"""
                        MATCH (s1:Station {{name: '{row["station_a"].replace('"', '')}'}}), (s2:Station {{name: '{row["station_b"].replace('"', '')}'}})
                        CREATE (s1)-[d:station_link {{distance_km: {row["distance_km"]}, time_min: {row["time_min"]} }}]->(s2)
                        RETURN d
                    """

                    # 构造 SQL 查询以执行创建边操作
                    create_edge_sql_query = text(f"""
                        SELECT * FROM ag_catalog.cypher('GuangZhou', 
                            $${create_edge_query}$$
                        ) AS (d agtype)
                    """)

                    result = session.execute(create_edge_sql_query).fetchall()
                    session.commit()
                    print(f"成功创建从 {row['station_a']} 到 {row['station_b']} 的 station_link 边。")

    except Exception as e:
        session.rollback()
        print(f"插入边时出错: {e}")