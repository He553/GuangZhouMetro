from ..extensions import db


class Link(db.Model):
    __tablename__ = 'link'

    from_id = db.Column(db.String, db.ForeignKey('stations.id'), primary_key=True)  # 改为String
    to_id = db.Column(db.String, db.ForeignKey('stations.id'), primary_key=True)  # 改为String
    line = db.Column(db.String)
    distance_km = db.Column(db.Float)
