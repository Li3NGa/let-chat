import pytest
from security.message_filter import MessageFilter


class TestMessageFilter:
    """消息过滤器测试"""

    def test_filter_init(self):
        f = MessageFilter()
        assert f.block_words is not None

    def test_contains_blocked_true(self):
        f = MessageFilter(['spam', '广告'])
        assert f.contains_blocked('这是spam消息') is True
        assert f.contains_blocked('这里有广告') is True

    def test_contains_blocked_false(self):
        f = MessageFilter(['spam'])
        assert f.contains_blocked('正常消息') is False

    def test_filter_removes_blocked_word(self):
        f = MessageFilter(['spam'])
        result = f.filter('这是spam内容')
        assert 'spam' not in result
        assert '***' in result

    def test_filter_normal_message(self):
        f = MessageFilter(['spam'])
        result = f.filter('正常的聊天内容')
        assert result == '正常的聊天内容'

    def test_filter_empty_content(self):
        f = MessageFilter()
        assert f.filter('') is None
        assert f.filter('   ') is None

    def test_filter_case_insensitive(self):
        f = MessageFilter(['SPAM'])
        assert f.contains_blocked('spam') is True
        assert f.contains_blocked('SpAm') is True

    def test_add_word(self):
        f = MessageFilter()
        f.add_word('newword')
        assert f.contains_blocked('newword test') is True

    def test_remove_word(self):
        f = MessageFilter(['test'])
        assert f.contains_blocked('test') is True
        f.remove_word('test')
        assert f.contains_blocked('test') is False
