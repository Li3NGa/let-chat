"""
应用启动入口
"""
import os
from app import create_app, socketio


def main():
    app = create_app()
    
    host = app.config.get("HOST", "0.0.0.0")
    port = app.config.get("PORT", 5000)
    debug = app.config.get("DEBUG", False)
    
    app.logger.info(f"Starting server on {host}:{port}")
    
    socketio.run(
        app,
        host=host,
        port=port,
        debug=debug,
        allow_unsafe_werkzeug=True,
    )


if __name__ == "__main__":
    main()
