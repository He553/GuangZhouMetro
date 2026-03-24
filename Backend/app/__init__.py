from flask import Flask
from flask_cors import CORS  # 新增导入
from flask_migrate import Migrate
from .extensions import db
from .config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 启用 CORS 支持（新增部分）
    CORS(app, supports_credentials=True, resources={
        r"/*": {
            "origins": "http://localhost:5173",  # 生产环境应替换为具体的前端域名
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            # "allow_headers": ["Content-Type", "Authorization"]
        }
    })

    # 初始化扩展
    db.init_app(app)

    # 注册路由蓝图
    from .auth.routes import auth_bp
    from .metro.routes import metro_bp
    from .traffic.routes import traffic_bp
    from .chart.routes import chart_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')     # 集中为蓝图添加前缀，蓝图下的路由经由这个前缀访问
    app.register_blueprint(metro_bp, url_prefix='/metro')
    app.register_blueprint(traffic_bp, url_prefix='/traffic')
    app.register_blueprint(chart_bp, url_prefix='/chart')

    # 如果要基于同一个routes.py使用多个前缀均可访问，那么在routes.py中创建多个蓝图，并在这里注册添加不同的前缀
    # 例如基于同一个routes的蓝图，A、B为这两个蓝图的前缀，则/A/id与/B/id访问的实际是同一个路由，使得前端相似请求虽然逻辑上分开了，但是执行效果一样

    # 数据库迁移
    migrate = Migrate(app, db)

    return app