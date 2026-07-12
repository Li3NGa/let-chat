"""
路由模块
注册所有HTTP路由
"""
from flask import render_template, request, jsonify

from extensions import limiter
from services.chat_service import ChatService
from services.room_service import RoomService
from services.online_service import OnlineService
from services.ban_service import BanService


chat_service = ChatService()
room_service = RoomService()
online_service = OnlineService()
ban_service = BanService()


def register_routes(app):
    """注册所有路由"""
    
    @app.route("/")
    def index():
        """首页"""
        return render_template("index.html")
    
    @app.route("/health")
    def health_check():
        """健康检查端点"""
        from extensions import db, redis_client
        
        status = "healthy"
        checks = {}
        
        # 数据库检查
        try:
            db.session.execute("SELECT 1")
            checks["database"] = "ok"
        except Exception as e:
            checks["database"] = f"error: {str(e)}"
            status = "degraded"
        
        # Redis检查
        try:
            if redis_client:
                redis_client.ping()
                checks["redis"] = "ok"
            else:
                checks["redis"] = "disabled"
        except Exception as e:
            checks["redis"] = f"error: {str(e)}"
            status = "degraded"
        
        # 在线状态
        checks["online_connections"] = online_service.total_connections()
        checks["online_users"] = online_service.total_online()
        
        return jsonify({
            "status": status,
            "checks": checks,
            "version": "2.0.0",
        })
    
    @app.route("/api/history")
    @limiter.limit("60 per minute")
    def get_history():
        """获取历史消息API"""
        room_id = request.args.get("room_id", "default")
        limit = min(int(request.args.get("limit", 50)), 200)
        before_id = request.args.get("before_id", type=int)
        
        messages = chat_service.get_history(room_id, limit=limit, before_id=before_id)
        
        return jsonify({
            "success": True,
            "data": {
                "messages": messages,
                "room_id": room_id,
                "count": len(messages),
            }
        })
    
    @app.route("/api/online")
    @limiter.limit("30 per minute")
    def get_online():
        """获取在线人数"""
        room_id = request.args.get("room_id", "default")
        return jsonify({
            "success": True,
            "data": {
                "count": room_service.online_count(room_id),
                "room_id": room_id,
                "total_connections": online_service.total_connections(),
            }
        })
    
    @app.route("/api/rooms")
    @limiter.limit("10 per minute")
    def get_rooms():
        """获取活跃房间列表"""
        rooms = room_service.get_all_rooms()
        room_info = [
            {"room_id": rid, "online_count": room_service.online_count(rid)}
            for rid in rooms
        ]
        return jsonify({
            "success": True,
            "data": {
                "rooms": room_info,
                "total": len(rooms),
            }
        })
    
    # ==================== 管理员接口（简易版） ====================
    
    @app.route("/admin/status")
    def admin_status():
        """管理员状态面板"""
        return jsonify({
            "success": True,
            "data": {
                "total_connections": online_service.total_connections(),
                "total_users": online_service.total_online(),
                "active_rooms": len(room_service.get_all_rooms()),
                "active_bans": len(ban_service.get_all_bans()),
            }
        })
    
    @app.route("/admin/ban", methods=["POST"])
    def admin_ban():
        """封禁用户"""
        data = request.get_json() or {}
        identifier = data.get("identifier")
        ban_type = data.get("type", "username")
        duration = data.get("duration")  # 秒，None为永久
        reason = data.get("reason", "")
        
        if not identifier:
            return jsonify({"success": False, "error": "identifier required"}), 400
        
        if ban_type == "ip":
            ban_service.ban_ip(identifier, reason=reason, duration_seconds=duration)
        else:
            ban_service.ban_user(identifier, reason=reason, duration_seconds=duration)
        
        return jsonify({"success": True, "message": "banned"})
    
    @app.route("/admin/unban/<identifier>", methods=["POST"])
    def admin_unban(identifier):
        """解除封禁"""
        ban_service.unban(identifier)
        return jsonify({"success": True, "message": "unbanned"})
    
    @app.route("/admin/bans")
    def admin_bans():
        """获取封禁列表"""
        bans = ban_service.get_all_bans()
        return jsonify({
            "success": True,
            "data": [
                {
                    "identifier": b.identifier,
                    "type": b.ban_type,
                    "reason": b.reason,
                    "expires_at": b.expires_at.isoformat() if b.expires_at else None,
                    "created_at": b.created_at.isoformat(),
                }
                for b in bans
            ]
        })
