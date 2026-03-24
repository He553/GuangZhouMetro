from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base
from sqlalchemy.exc import IntegrityError
from Link import connect_to_database
import csv
from sqlalchemy import inspect  # 用于检查表是否存在

Base = declarative_base()


class Traffic(Base):
    """2025年交通流量数据表"""
    __tablename__ = 'tra'  # 注意：原要求是traffic_2025，但这里拼写为traffic_2025

    id = Column(String, primary_key=True)  # 站点ID，字符串类型
    traffic = Column(Integer)  # 流量值，整数
    year = Column(Integer)  # 年份，整数
    month = Column(Integer)  # 月份，整数
    day = Column(Integer)  # 日，整数
    hour = Column(Integer)  # 小时，整数


def check_and_create_table(session):
    """
    检查表是否存在，不存在则创建

    参数:
        session: SQLAlchemy的session对象
    """
    inspector = inspect(session.get_bind())

    # 检查表是否已存在
    if not inspector.has_table(Traffic2025.__tablename__):
        try:
            # 创建表
            Traffic2025.__table__.create(session.get_bind())
            print(f"表 {Traffic2025.__tablename__} 创建成功")
        except Exception as e:
            print(f"创建表时出错: {e}")
            session.rollback()
            raise
    else:
        print(f"表 {Traffic2025.__tablename__} 已存在，无需创建")


def insert_traffic_from_csv(session, csv_file_path, batch_size=100):
    """
    从CSV文件读取交通流量数据并分批插入数据库
    batch_size: 每批插入的记录数，建议50-200之间
    """
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            traffic_data = list(reader)

        total_rows = len(traffic_data)
        success_rows = 0

        for i in range(1, total_rows, batch_size):
            batch = traffic_data[i:i + batch_size]
            try:
                for traffic in batch:
                    # 创建Traffic2025对象
                    new_traffic = Traffic(
                        id=traffic['id'],
                        traffic=int(traffic['traffic']),
                        year=int(traffic['year']),
                        month=int(traffic['month']),
                        day=int(traffic['day']),
                        hour=int(traffic['hour'])
                    )
                    session.add(new_traffic)

                # 提交当前批次
                session.commit()
                success_rows += len(batch)
                print(f"已插入 {success_rows}/{total_rows} 条记录")

            except Exception as e:
                session.rollback()
                print(f"批次 {i // batch_size} 插入失败: {e}")
                # 可以添加重试逻辑或跳过继续

        print(f"最终结果: 成功插入 {success_rows}/{total_rows} 条记录")

    except Exception as e:
        session.rollback()
        print(f"处理CSV文件时出错: {e}")
        raise


if __name__ == '__main__':
    # 连接到数据库
    session = connect_to_database()

    # 检查并创建表
    # check_and_create_table(session)
    """
    try:
        engine = session.get_bind()
        Base.metadata.create_all(engine)

        print("表创建成功")
    except:
        exit(0)

    """
    # 插入CSV数据（请替换为您的实际CSV文件路径）
    csv_file_path = '..\\traffic_202512.csv'  # 请修改为您的CSV文件路径
    insert_traffic_from_csv(session, csv_file_path)

    # 关闭session
    session.close()

