from app import create_app

# 创建 Flask 应用实例
app = create_app()

# 启用服务器
if __name__ == '__main__':
    # 启动开发服务器
    app.run(
        host='0.0.0.0',  # 允许所有网络接口访问
        port=5000,       # 默认端口
        debug=True       # 调试模式（生产环境应设为False）
    )
