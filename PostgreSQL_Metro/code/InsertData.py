from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base
from Link import *
import json
from sqlalchemy.exc import IntegrityError

Base = declarative_base()


class Station(Base):
    __tablename__ = 'stations'

    id = Column(String, primary_key=True)  # 改为String
    name = Column(String)
    line = Column(String)
    isTransfer = Column(Boolean)
    x = Column(Float)
    y = Column(Float)


class Link(Base):
    __tablename__ = 'link'

    from_id = Column(String, ForeignKey('stations.id'), primary_key=True)  # 改为String
    to_id = Column(String, ForeignKey('stations.id'), primary_key=True)  # 改为String
    line = Column(String)
    distance_km = Column(Float)


class User(Base):
    __tablename__ = 'usr'

    id = Column(Integer, primary_key=True)
    usr = Column(String)
    pwd = Column(String)


def create_tables(session):
    """
    创建所有定义的表

    参数:
        session: SQLAlchemy的session对象
    """
    try:
        # 获取底层引擎
        engine = session.get_bind()

        # 创建所有表

        Base.metadata.create_all(engine)

        print("表创建成功")
    except Exception as e:
        print(f"创建表时出错: {e}")
        # 根据你的需求决定是否要回滚
        session.rollback()
        raise


def insert_stations_from_json(session, json_file_path):
    """
    从JSON文件读取stations数据并插入数据库

    参数:
        session: SQLAlchemy的session对象
        json_file_path: stations数据的JSON文件路径
    """
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            stations_data = json.load(f)

        # 假设JSON数据是数组形式，每个元素是一个station记录
        for station in stations_data:
            # 创建Station对象
            new_station = Station(
                id=station['id'],
                name=station['label'],
                line=station['line'],
                isTransfer=station.get('isTransfer', False),  # 使用默认值False
                x=station['x'],
                y=station['y']
            )

            # 添加到session
            session.add(new_station)

        # 提交事务
        session.commit()
        print(f"成功插入 {len(stations_data)} 条stations记录")

    except IntegrityError:
        session.rollback()
        print("遇到重复ID，已回滚")
    except Exception as e:
        session.rollback()
        print(f"插入stations数据时出错: {e}")
        raise


def insert_links_from_json(session, json_file_path):
    """
    从JSON文件读取link数据并插入数据库

    参数:
        session: SQLAlchemy的session对象
        json_file_path: link数据的JSON文件路径
    """
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            links_data = json.load(f)

        for link in links_data:
            # 创建Link对象
            new_link = Link(
                from_id=link['from'],
                to_id=link['to'],
                line=link['line'],
                distance_km=link['distance']
            )

            # 添加到session
            session.add(new_link)

        # 提交事务
        session.commit()
        print(f"成功插入 {len(links_data)} 条link记录")

    except IntegrityError:
        session.rollback()
        print("遇到外键约束或重复链接，已回滚")
    except Exception as e:
        session.rollback()
        print(f"插入links数据时出错: {e}")
        raise


if __name__ == '__main__':
    session = connect_to_database()

    # insert_stations_from_json(session, '..\\datas\\stations.json')

    session.add(User(id=1,usr='Chen',pwd='123456'))
    session.commit()
