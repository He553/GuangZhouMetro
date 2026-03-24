from ..extensions import db


# 数据模型db.Model与Base的不同？？？？？？
# psql中创建带_或数字的表名时的卡顿？死机？问题
# 存在问题：Model数据模型在单一id多记录匹配时，只会认为该id唯一表示一行记录，从而导致查询结果只有一个 --> 改用test包裹psql语句查询
# 使用text包裹psql查询结果类型为<sqlalchemy.engine.row.Row>，支持与model的查询模式，比如查询id键为a.id，而不是a['id']
class Traffic(db.Model):
    """2025年交通流量数据表"""
    __tablename__ = 'tra'

    id = db.Column(db.String, primary_key=True)  # 站点ID，字符串类型
    traffic = db.Column(db.Integer)  # 流量值，整数
    year = db.Column(db.Integer)  # 年份，整数
    month = db.Column(db.Integer)  # 月份，整数
    day = db.Column(db.Integer)  # 日，整数
    hour = db.Column(db.Integer)  # 小时，整数
