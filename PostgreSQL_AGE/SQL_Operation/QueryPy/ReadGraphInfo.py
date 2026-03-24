from Package_AGE_Query import *

if __name__ == '__main__':
    DATABASE_URL = 'postgresql://he:123456@10.23.80.3:5432/subway'

    # 创建SQLAlchemy引擎
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)  # 创建Session类
    session = Session()  # 实例化Session对象

    check_age_extension(session)
    create_age_graph(session)
    print('-' * 16)

    print("[1]地铁站   [2]地点   [3]店铺")
    while True:
        tag = 0
        print("本次查询选项：",end='')
        tag = int(input())

        if tag == 0:
            print('-' * 16)
            break
        else:
            print("输入地铁站名：",end='')
            station = input()

            if tag == 1:
                print("输入查询跳点次数：", end='')
                hop = int(input())
                results = query_stations(station, session, hop)
                for i in results:
                    print(i)
            elif tag == 2:
                datas = query_place(station, session)
                for data in datas:
                    print(data)
            else:
                datas = query_foodshop(station, session)
                for data in datas:
                    print(data)


    """
    result = get_node_keys_by_label(session)
    for node in result:
        print(node, end=":")
        print(result[node])
    """

    """

    """



    """

    """

    session.close()
