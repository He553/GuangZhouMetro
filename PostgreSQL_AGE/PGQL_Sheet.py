from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text


def connect_to_database():
    try:
        # 创建数据库引擎
        engine = create_engine(
            "postgresql+psycopg2://he:123456@10.23.80.3:5432/subway"
        )
        # 创建会话工厂
        Session = sessionmaker(bind=engine)
        # 创建会话
        session = Session()

        setup_queries = [
            "LOAD 'age';",
            "SET search_path = ag_catalog, '$user', public;"
        ]
        for query in setup_queries:
            session.execute(text(query))
        session.commit()

        print("Connected to the database and executed AGE setup commands.")
        return session
    except Exception as e:
        print("Error while connecting to PostgreSQL or executing AGE setup commands", e)
        return None


def get_edge_node_info(session):
    try:
        # 查找 GuangZhou 图中所有有 properties 字段的边
        query = text("""
            SELECT *
            FROM cypher('GuangZhou', $$
                MATCH (n1)-[s]->(n2)
                WHERE s.properties IS NOT NULL
                RETURN properties(n1)['station_id'] as start_station_id,
                       properties(n2)['station_id'] as end_station_id,
                       properties(s)['distance_km'] as distance_km
            $$) as (start_station_id agtype, end_station_id agtype, distance_km agtype);
        """)
        result = session.execute(query).fetchall()
        return result
    except Exception as e:
        print(f"An error occurred: {e}")
        session.rollback()
        return []
    finally:
        pass


if __name__ == "__main__":
    session = connect_to_database()
    if session:
        result = get_edge_node_info(session)
        for row in result:
            print(row)
        session.close()
