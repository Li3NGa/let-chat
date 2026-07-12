import pytest
from utils.nickname import generate_nickname
from security.message_filter import MessageFilter


class TestNicknameGenerator:
    """昵称生成器测试"""

    def test_generate_returns_string(self):
        name = generate_nickname()
        assert isinstance(name, str)
        assert len(name) > 0

    def test_generate_from_name_list(self):
        from utils.nickname import NAMES
        name = generate_nickname()
        assert name in NAMES


class TestResponseUtils:
    """响应工具测试"""

    def test_success_response(self):
        from utils.response import success
        result = success({'key': 'value'})
        assert result['success'] is True
        assert result['data']['key'] == 'value'

    def test_success_no_data(self):
        from utils.response import success
        result = success()
        assert result['success'] is True
        assert result['data'] is None

    def test_error_response(self):
        from utils.response import error
        result = error('something wrong')
        assert result['success'] is False
        assert result['message'] == 'something wrong'
