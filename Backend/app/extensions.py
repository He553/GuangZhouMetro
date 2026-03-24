# Flask 扩展配置

from flask_sqlalchemy import SQLAlchemy

# 这里只是创建SQLAlchemy实例，但尚未绑定到Flask应用
# 需要后续调用init_app()或在应用上下文中使用
db = SQLAlchemy()  # 此时db没有关联的app
