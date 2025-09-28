#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
时间信息解析和标准化处理模块
提供智能的时间信息提取、解析和格式化功能
"""

import re
import jieba
from datetime import datetime, timedelta
import logging

class TimeParser:
    def __init__(self):
        # 月份映射
        self.month_map = {
            '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6,
            '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '十二': 12,
            '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
            '7': 7, '8': 8, '9': 9, '10': 10, '11': 11, '12': 12
        }
        
        # 时间关键词和模式
        self.time_keywords = {
            'registration': [
                '报名', '申报', '征集', '投稿', '提交', '递交', '申请',
                '注册', '登记', '填报', '上报', '申请截止'
            ],
            'competition': [
                '竞赛', '比赛', '大赛', '竞技', '赛事', '举办', '进行',
                '开展', '实施', '评审', '评选', '决赛', '复赛', '初赛'
            ]
        }
        
        # 复杂时间模式
        self.complex_patterns = [
            # 完整日期格式
            r'(\d{4})年(\d{1,2})月(\d{1,2})日?[-~至到](\d{4})年(\d{1,2})月(\d{1,2})日?',
            r'(\d{4})年(\d{1,2})月(\d{1,2})日?[-~至到](\d{1,2})月(\d{1,2})日?',
            r'(\d{1,2})月(\d{1,2})日?[-~至到](\d{1,2})月(\d{1,2})日?',
            
            # 单个日期
            r'(\d{4})年(\d{1,2})月(\d{1,2})日?',
            r'(\d{1,2})月(\d{1,2})日?',
            
            # 相对时间
            r'即日起[-~至到](\d{1,2})月(\d{1,2})日?',
            r'(\d{1,2})月(\d{1,2})日?前',
            r'(\d{1,2})月(\d{1,2})日?截止',
            
            # 中文数字格式
            r'([一二三四五六七八九十]+)月([一二三四五六七八九十]+)日?',
        ]

    def extract_time_contexts(self, text):
        """提取包含时间信息的上下文"""
        # 分句处理
        sentences = re.split(r'[。！？；\n]', text)
        time_contexts = []
        
        for sentence in sentences:
            # 检查是否包含时间模式
            has_time = False
            for pattern in self.complex_patterns:
                if re.search(pattern, sentence):
                    has_time = True
                    break
            
            if has_time:
                time_contexts.append(sentence.strip())
        
        return time_contexts

    def classify_time_type(self, context):
        """分类时间类型（报名时间或竞赛时间）"""
        context_lower = context.lower()
        
        registration_score = 0
        competition_score = 0
        
        # 计算关键词得分
        for keyword in self.time_keywords['registration']:
            if keyword in context_lower:
                registration_score += 1
        
        for keyword in self.time_keywords['competition']:
            if keyword in context_lower:
                competition_score += 1
        
        # 特殊规则
        if '截止' in context or '前' in context:
            registration_score += 2
        
        if '举办' in context or '进行' in context:
            competition_score += 2
        
        if registration_score > competition_score:
            return 'registration'
        elif competition_score > registration_score:
            return 'competition'
        else:
            return 'unknown'

    def parse_time_from_context(self, context):
        """从上下文中解析时间信息"""
        time_info = {
            'type': self.classify_time_type(context),
            'raw_text': context,
            'parsed_time': None,
            'confidence': 0
        }
        
        # 尝试各种时间模式
        for pattern in self.complex_patterns:
            match = re.search(pattern, context)
            if match:
                parsed_time = self.parse_time_match(match, pattern)
                if parsed_time:
                    time_info['parsed_time'] = parsed_time
                    time_info['confidence'] = self.calculate_confidence(context, parsed_time)
                    break
        
        return time_info

    def parse_time_match(self, match, pattern):
        """解析时间匹配结果"""
        groups = match.groups()
        current_year = datetime.now().year
        
        try:
            if len(groups) == 6:  # 完整的年月日到年月日
                start_year, start_month, start_day, end_year, end_month, end_day = groups
                return f"{start_year}年{start_month}月{start_day}日-{end_year}年{end_month}月{end_day}日"
            
            elif len(groups) == 5:  # 年月日到月日
                start_year, start_month, start_day, end_month, end_day = groups
                return f"{start_year}年{start_month}月{start_day}日-{start_year}年{end_month}月{end_day}日"
            
            elif len(groups) == 4:  # 月日到月日
                start_month, start_day, end_month, end_day = groups
                return f"{current_year}年{start_month}月{start_day}日-{current_year}年{end_month}月{end_day}日"
            
            elif len(groups) == 3:  # 年月日
                year, month, day = groups
                return f"{year}年{month}月{day}日"
            
            elif len(groups) == 2:  # 月日
                month, day = groups
                # 处理中文数字
                if month in self.month_map:
                    month = str(self.month_map[month])
                return f"{current_year}年{month}月{day}日"
            
        except Exception as e:
            logging.warning(f"解析时间匹配失败: {e}")
            return None
        
        return None

    def calculate_confidence(self, context, parsed_time):
        """计算解析置信度"""
        confidence = 50  # 基础置信度
        
        # 关键词加分
        if any(keyword in context for keyword in self.time_keywords['registration']):
            confidence += 20
        if any(keyword in context for keyword in self.time_keywords['competition']):
            confidence += 20
        
        # 格式完整性加分
        if '年' in parsed_time and '月' in parsed_time and '日' in parsed_time:
            confidence += 15
        
        # 时间范围加分
        if '-' in parsed_time:
            confidence += 10
        
        return min(confidence, 100)

    def extract_all_times(self, text):
        """提取文本中的所有时间信息"""
        contexts = self.extract_time_contexts(text)
        all_times = []
        
        for context in contexts:
            time_info = self.parse_time_from_context(context)
            if time_info['parsed_time']:
                all_times.append(time_info)
        
        return all_times

    def get_best_times(self, text):
        """获取最佳的报名时间和竞赛时间"""
        all_times = self.extract_all_times(text)
        
        registration_times = [t for t in all_times if t['type'] == 'registration']
        competition_times = [t for t in all_times if t['type'] == 'competition']
        
        # 选择置信度最高的时间
        best_registration = None
        best_competition = None
        
        if registration_times:
            best_registration = max(registration_times, key=lambda x: x['confidence'])
        
        if competition_times:
            best_competition = max(competition_times, key=lambda x: x['confidence'])
        
        return {
            'registration_time': best_registration['parsed_time'] if best_registration else None,
            'competition_time': best_competition['parsed_time'] if best_competition else None,
            'registration_confidence': best_registration['confidence'] if best_registration else 0,
            'competition_confidence': best_competition['confidence'] if best_competition else 0,
            'all_times': all_times
        }

    def extract_months(self, time_str):
        """从时间字符串中提取月份信息
        
        Args:
            time_str: 时间字符串，如"5-8月"、"10月"等
            
        Returns:
            list: 月份列表，如[5, 6, 7, 8]
        """
        if not time_str:
            return []
        
        months = []
        try:
            # 移除常见的中文字符和标点
            clean_str = time_str.replace('月', '').replace('年', '').replace('日', '')
            clean_str = clean_str.replace('报名', '').replace('时间', '').replace('：', '').replace(':', '')
            clean_str = clean_str.replace('截止', '').replace('前', '').replace('至', '').replace('到', '')
            clean_str = clean_str.strip()
            
            # 处理范围格式，如"5-8"、"5~8"
            range_patterns = [r'(\d+)[-~](\d+)', r'(\d+)至(\d+)', r'(\d+)到(\d+)']
            for pattern in range_patterns:
                match = re.search(pattern, clean_str)
                if match:
                    start_month = int(match.group(1))
                    end_month = int(match.group(2))
                    if 1 <= start_month <= 12 and 1 <= end_month <= 12:
                        months = list(range(start_month, end_month + 1))
                        break
            
            # 如果没有找到范围，查找单个月份
            if not months:
                # 查找所有数字
                month_matches = re.findall(r'\d+', clean_str)
                for month_str in month_matches:
                    month = int(month_str)
                    if 1 <= month <= 12:
                        months.append(month)
                
                # 去重并排序
                months = sorted(list(set(months)))
            
            # 处理中文数字
            if not months:
                for chinese_month, month_num in self.month_map.items():
                    if chinese_month in time_str and len(chinese_month) > 1:  # 避免匹配单个字符
                        months.append(month_num)
                
                months = sorted(list(set(months)))
                    
        except Exception as e:
            logging.warning(f"解析月份信息失败: {time_str}, 错误: {e}")
        
        return months
    
    def get_registration_months(self, text):
        """获取报名月份信息
        
        Args:
            text: 竞赛信息文本
            
        Returns:
            list: 报名月份列表
        """
        result = self.get_best_times(text)
        registration_time = result.get('registration_time')
        
        if registration_time:
            return self.extract_months(registration_time)
        
        return []

    def standardize_time_format(self, time_str):
        """标准化时间格式为简洁形式"""
        if not time_str:
            return None
        
        # 移除年份，只保留月日
        simplified = re.sub(r'\d{4}年', '', time_str)
        
        # 标准化分隔符
        simplified = re.sub(r'[-~至到]', '-', simplified)
        
        # 移除多余的"日"字
        simplified = re.sub(r'日-', '-', simplified)
        simplified = re.sub(r'日$', '', simplified)
        
        return simplified

def test_time_parser():
    """测试时间解析器"""
    parser = TimeParser()
    
    test_texts = [
        "报名时间：2024年3月15日至4月30日",
        "竞赛时间：2024年10月15日-11月30日",
        "即日起至5月20日接受报名",
        "比赛将于6月10日举办",
        "申请截止时间为3月31日"
    ]
    
    for text in test_texts:
        result = parser.get_best_times(text)
        print(f"文本: {text}")
        print(f"报名时间: {result['registration_time']} (置信度: {result['registration_confidence']})")
        print(f"竞赛时间: {result['competition_time']} (置信度: {result['competition_confidence']})")
        print("-" * 50)

if __name__ == "__main__":
    test_time_parser()