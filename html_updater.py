#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTML文件更新器
用于精确更新HTML文件中的竞赛时间信息
"""

import re
import json
import os
import logging
from datetime import datetime
from typing import Dict, List, Optional

class HTMLUpdater:
    def __init__(self, html_file_path: str):
        self.html_file_path = html_file_path
        self.backup_dir = os.path.join(os.path.dirname(html_file_path), 'backups')
        
        # 确保备份目录存在
        os.makedirs(self.backup_dir, exist_ok=True)

    def create_backup(self) -> str:
        """创建HTML文件备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f"index_backup_{timestamp}.html"
        backup_path = os.path.join(self.backup_dir, backup_filename)
        
        try:
            with open(self.html_file_path, 'r', encoding='utf-8') as source:
                with open(backup_path, 'w', encoding='utf-8') as backup:
                    backup.write(source.read())
            
            logging.info(f"备份文件已创建: {backup_path}")
            return backup_path
        except Exception as e:
            logging.error(f"创建备份失败: {e}")
            raise

    def extract_competitions_data(self) -> List[Dict]:
        """从HTML文件中提取竞赛数据"""
        try:
            with open(self.html_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找竞赛数据数组
            pattern = r'const competitions = (\[[\s\S]*?\]);'
            match = re.search(pattern, content)
            
            if not match:
                raise ValueError("无法找到竞赛数据数组")
            
            competitions_str = match.group(1)
            competitions = self.parse_js_array(competitions_str)
            
            logging.info(f"成功提取 {len(competitions)} 个竞赛数据")
            return competitions
            
        except Exception as e:
            logging.error(f"提取竞赛数据失败: {e}")
            raise

    def parse_js_array(self, js_str: str) -> List[Dict]:
        """解析JavaScript数组为Python对象"""
        competitions = []
        
        # 使用正则表达式提取每个对象
        object_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        objects = re.findall(object_pattern, js_str)
        
        for obj_str in objects:
            competition = self.parse_js_object(obj_str)
            if competition:
                competitions.append(competition)
        
        return competitions

    def parse_js_object(self, obj_str: str) -> Optional[Dict]:
        """解析单个JavaScript对象"""
        competition = {}
        
        # 定义字段模式
        field_patterns = {
            'id': r'id:\s*(\d+)',
            'name': r'name:\s*["\']([^"\']+)["\']',
            'registrationTime': r'registrationTime:\s*["\']([^"\']*)["\']',
            'competitionTime': r'competitionTime:\s*["\']([^"\']*)["\']',
            'fee': r'fee:\s*["\']([^"\']*)["\']',
            'format': r'format:\s*["\']([^"\']*)["\']',
            'probability': r'probability:\s*["\']([^"\']*)["\']',
            'recommendation': r'recommendation:\s*(\d+)',
            'category': r'category:\s*["\']([^"\']*)["\']',
            'description': r'description:\s*["\']([^"\']*)["\']',
            'officialWebsite': r'officialWebsite:\s*["\']([^"\']*)["\']'
        }
        
        for field, pattern in field_patterns.items():
            match = re.search(pattern, obj_str)
            if match:
                value = match.group(1)
                # 转换数字类型
                if field in ['id', 'recommendation']:
                    try:
                        competition[field] = int(value)
                    except ValueError:
                        competition[field] = value
                else:
                    competition[field] = value
        
        return competition if competition.get('name') else None

    def update_competition_time(self, competition_id: int, registration_time: str = None, 
                              competition_time: str = None) -> bool:
        """更新指定竞赛的时间信息"""
        try:
            with open(self.html_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找指定ID的竞赛对象
            id_pattern = rf'(\{{[^}}]*id:\s*{competition_id}[^}}]*\}})'
            match = re.search(id_pattern, content)
            
            if not match:
                logging.warning(f"未找到ID为 {competition_id} 的竞赛")
                return False
            
            old_obj = match.group(1)
            new_obj = old_obj
            
            # 更新报名时间
            if registration_time is not None:
                reg_pattern = r'(registrationTime:\s*["\'])[^"\']*(["\'])'
                if re.search(reg_pattern, new_obj):
                    new_obj = re.sub(reg_pattern, f'\\1{registration_time}\\2', new_obj)
                else:
                    # 如果没有registrationTime字段，添加它
                    new_obj = re.sub(r'(\s*name:\s*["\'][^"\']+["\'],)', 
                                   f'\\1\n            registrationTime: "{registration_time}",', new_obj)
            
            # 更新竞赛时间
            if competition_time is not None:
                comp_pattern = r'(competitionTime:\s*["\'])[^"\']*(["\'])'
                if re.search(comp_pattern, new_obj):
                    new_obj = re.sub(comp_pattern, f'\\1{competition_time}\\2', new_obj)
                else:
                    # 如果没有competitionTime字段，添加它
                    new_obj = re.sub(r'(\s*registrationTime:\s*["\'][^"\']*["\'],)', 
                                   f'\\1\n            competitionTime: "{competition_time}",', new_obj)
            
            # 替换原对象
            content = content.replace(old_obj, new_obj)
            
            # 写入文件
            with open(self.html_file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logging.info(f"成功更新竞赛 {competition_id} 的时间信息")
            return True
            
        except Exception as e:
            logging.error(f"更新竞赛时间失败: {e}")
            return False

    def batch_update_times(self, updates: List[Dict]) -> Dict[str, int]:
        """批量更新竞赛时间"""
        results = {'success': 0, 'failed': 0}
        
        # 创建备份
        self.create_backup()
        
        for update in updates:
            competition_id = update.get('id')
            registration_time = update.get('registration_time')
            competition_time = update.get('competition_time')
            
            if not competition_id:
                logging.warning("更新数据缺少竞赛ID")
                results['failed'] += 1
                continue
            
            success = self.update_competition_time(
                competition_id, registration_time, competition_time
            )
            
            if success:
                results['success'] += 1
            else:
                results['failed'] += 1
        
        logging.info(f"批量更新完成: 成功 {results['success']} 个，失败 {results['failed']} 个")
        return results

    def find_competition_by_name(self, name: str) -> Optional[Dict]:
        """根据名称查找竞赛"""
        competitions = self.extract_competitions_data()
        
        for competition in competitions:
            if competition.get('name') == name:
                return competition
        
        return None

    def update_by_name(self, name: str, registration_time: str = None, 
                      competition_time: str = None) -> bool:
        """根据名称更新竞赛时间"""
        competition = self.find_competition_by_name(name)
        
        if not competition:
            logging.warning(f"未找到名称为 '{name}' 的竞赛")
            return False
        
        return self.update_competition_time(
            competition['id'], registration_time, competition_time
        )

    def validate_html_syntax(self) -> bool:
        """验证HTML文件语法"""
        try:
            with open(self.html_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 基本语法检查
            checks = [
                (r'const competitions = \[', "竞赛数据数组开始"),
                (r'\];', "竞赛数据数组结束"),
                (r'<script>', "脚本标签开始"),
                (r'</script>', "脚本标签结束"),
            ]
            
            for pattern, description in checks:
                if not re.search(pattern, content):
                    logging.error(f"HTML语法检查失败: {description}")
                    return False
            
            logging.info("HTML语法检查通过")
            return True
            
        except Exception as e:
            logging.error(f"HTML语法检查异常: {e}")
            return False

    def get_update_summary(self) -> Dict:
        """获取更新摘要信息"""
        competitions = self.extract_competitions_data()
        
        summary = {
            'total_competitions': len(competitions),
            'has_registration_time': 0,
            'has_competition_time': 0,
            'has_official_website': 0,
            'needs_update': []
        }
        
        for comp in competitions:
            if comp.get('registrationTime'):
                summary['has_registration_time'] += 1
            if comp.get('competitionTime'):
                summary['has_competition_time'] += 1
            if comp.get('officialWebsite'):
                summary['has_official_website'] += 1
            
            # 检查是否需要更新
            if comp.get('officialWebsite') and (
                not comp.get('registrationTime') or 
                not comp.get('competitionTime') or
                comp.get('registrationTime') == '' or
                comp.get('competitionTime') == ''
            ):
                summary['needs_update'].append({
                    'id': comp.get('id'),
                    'name': comp.get('name'),
                    'website': comp.get('officialWebsite')
                })
        
        return summary

def test_html_updater():
    """测试HTML更新器"""
    html_file = os.path.join(os.path.dirname(__file__), 'index.html')
    updater = HTMLUpdater(html_file)
    
    # 获取摘要信息
    summary = updater.get_update_summary()
    print("更新摘要:")
    print(f"总竞赛数: {summary['total_competitions']}")
    print(f"有报名时间: {summary['has_registration_time']}")
    print(f"有竞赛时间: {summary['has_competition_time']}")
    print(f"有官方网站: {summary['has_official_website']}")
    print(f"需要更新: {len(summary['needs_update'])}")
    
    # 验证HTML语法
    is_valid = updater.validate_html_syntax()
    print(f"HTML语法有效: {is_valid}")

if __name__ == "__main__":
    test_html_updater()