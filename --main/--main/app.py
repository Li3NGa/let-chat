"""
兼容层 - 旧入口文件
新代码请使用 run.py 或 from app import create_app
"""
from app import create_app, socketio

# 创建应用实例，兼容旧的直接导入方式
app = create_app()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
