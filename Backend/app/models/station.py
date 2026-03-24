from ..extensions import db


# 站点数据模型
class Station(db.Model):
    __tablename__ = 'stations'

    id = db.Column(db.String, primary_key=True)  # 改为String
    name = db.Column(db.String)
    line = db.Column(db.String)
    isTransfer = db.Column(db.Boolean)
    x = db.Column(db.Float)
    y = db.Column(db.Float)

    def __repr__(self):
        return f'<Station {self.name} ({self.station_id})>'