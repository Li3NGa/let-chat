import pytest
from app import create_app
from extensions import db


@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app('testing')

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """测试客户端"""
    return app.test_client()


class TestHealthCheck:
    """健康检查测试"""

    def test_health_endpoint(self, client):
        response = client.get('/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'ok'
        assert 'database' in data

    def test_health_includes_version(self, client):
        response = client.get('/health')
        data = response.get_json()
        assert 'version' in data


class TestHistoryAPI:
    """历史消息API测试"""

    def test_history_endpoint_exists(self, client):
        response = client.get('/api/history')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'messages' in data['data']

    def test_history_returns_list(self, client):
        response = client.get('/api/history')
        data = response.get_json()
        assert isinstance(data['data']['messages'], list)

    def test_history_limit_param(self, client):
        response = client.get('/api/history?limit=10')
        data = response.get_json()
        assert len(data['data']['messages']) <= 10


class TestOnlineAPI:
    """在线用户API测试"""

    def test_online_endpoint_exists(self, client):
        response = client.get('/api/online')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'count' in data['data']

    def test_online_default_room(self, client):
        response = client.get('/api/online')
        data = response.get_json()
        assert data['data']['room_id'] == 'default'
        assert isinstance(data['data']['count'], int)


class TestIndexPage:
    """首页测试"""

    def test_index_page(self, client):
        response = client.get('/')
        assert response.status_code == 200
        assert b'chat' in response.data.lower() or b'聊天室' in response.data


class Test404:
    """404测试"""

    def test_404_page(self, client):
        response = client.get('/nonexistent-page')
        assert response.status_code == 404
        data = response.get_json()
        assert data['success'] is False
