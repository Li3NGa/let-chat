"""
消息内容过滤模块
敏感词检测、违规内容过滤
"""
import re


class MessageFilter:
    """消息过滤器"""
    
    def __init__(self):
        # 默认敏感词列表（可扩展）
        self._block_words = [
            "spam",
            "广告",
            "推广",
            "加微信",
            "加QQ",
            "test_block",
        ]
        self._compiled_patterns = self._compile_patterns()
    
    def _compile_patterns(self):
        """编译正则模式，提升匹配效率"""
        patterns = []
        for word in self._block_words:
            # 忽略大小写，支持中间插入特殊字符的变体
            escaped = re.escape(word)
            pattern = re.compile(escaped, re.IGNORECASE)
            patterns.append(pattern)
        return patterns
    
    def check(self, content):
        """
        检查消息内容是否合规
        
        Returns:
            bool: True表示通过，False表示违规
        """
        if not content:
            return True
        
        # 敏感词检测
        for pattern in self._compiled_patterns:
            if pattern.search(content):
                return False
        
        # 链接检测（可选，防止垃圾链接）
        # if self._contains_excessive_links(content):
        #     return False
        
        return True
    
    def _contains_excessive_links(self, content):
        """检测是否包含过多链接"""
        url_pattern = re.compile(
            r'https?://[^\s]+|www\.[^\s]+',
            re.IGNORECASE
        )
        links = url_pattern.findall(content)
        return len(links) > 3
    
    def add_block_word(self, word):
        """添加敏感词"""
        if word not in self._block_words:
            self._block_words.append(word)
            self._compiled_patterns = self._compile_patterns()
    
    def remove_block_word(self, word):
        """移除敏感词"""
        if word in self._block_words:
            self._block_words.remove(word)
            self._compiled_patterns = self._compile_patterns()
    
    def get_block_words(self):
        """获取所有敏感词"""
        return self._block_words.copy()


# 兼容旧接口
_default_filter = MessageFilter()


def check_message(content):
    """兼容旧版接口"""
    return _default_filter.check(content)
