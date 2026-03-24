import os


class Config:
    # SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = 'postgresql://dirk:231018@10.23.80.3/metro'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CORS 配置
    CORS_ORIGINS = 'http://localhost:5173'  # 生产环境应设置为具体的前端域名
    CORS_SUPPORTS_CREDENTIALS = True
