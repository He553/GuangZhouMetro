from Package_AGE_CREATE import *

if __name__ == '__main__':
    DATABASE_URL = 'postgresql://he:123456@10.23.80.3:5432/subway'

    # 创建SQLAlchemy引擎
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)  # 创建Session类
    session = Session()  # 实例化Session对象

    check_age_extension(session)
    create_age_graph(session)
    print('-' * 16)


    insert_nodes_from_csv_station('../../RowData\\Station_Table.csv', session)
    print('-' * 16)
    #insert_nodes_from_csv_attraction('../../RowData\\Place_Table.csv', session)
    print('-' * 16)
    # create_edges_from_csv("../../RowData\\Place_Station_Link.csv", session)
    print('-' * 16)
    #insert_nodes_from_csv_foodshop("../../RowData\\RowData\\FoodShop_Table.csv", session)
    print('-' * 16)


    # create_edges_from_csv_food(".\\..\\RowData\\FoodShop_Table.csv", session)
    create_stations_link_edge("../../RowData\\Station_Link.csv", session)
    print("程序结束.")
