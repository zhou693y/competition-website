#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
竞赛信息自动爬取更新系统
简化版本 - 只使用requests和内置模块
"""

import requests
import re
import json
import logging
import time
import os
from datetime import datetime
from urllib.parse import urljoin, urlparse
import html

# 导入自定义模块
from time_parser import TimeParser
from html_updater import HTMLUpdater

class CompetitionCrawler:
    def __init__(self, html_file='index.html'):
        self.html_file = html_file
        self.time_parser = TimeParser()
        self.html_updater = HTMLUpdater(html_file)
        
        # 设置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('competition_crawler.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # 请求配置
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # 爬取统计
        self.stats = {
            'total_competitions': 0,
            'crawled_competitions': 0,
            'successful_updates': 0,
            'failed_crawls': 0,
            'start_time': None,
            'end_time': None
        }

    def extract_text_from_html(self, html_content):
        """从HTML内容中提取纯文本"""
        try:
            # 移除script和style标签
            html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
            html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
            
            # 移除HTML标签
            text = re.sub(r'<[^>]+>', '', html_content)
            
            # 解码HTML实体
            text = html.unescape(text)
            
            # 清理空白字符
            text = re.sub(r'\s+', ' ', text).strip()
            
            return text
        except Exception as e:
            self.logger.error(f"提取文本失败: {e}")
            return ""

    def crawl_website(self, url, timeout=15):
        """爬取网站内容"""
        try:
            self.logger.info(f"开始爬取网站: {url}")
            
            # 验证URL
            parsed_url = urlparse(url)
            if not parsed_url.scheme or not parsed_url.netloc:
                self.logger.error(f"无效的URL: {url}")
                return None
            
            # 发送请求
            response = self.session.get(url, timeout=timeout, allow_redirects=True)
            response.raise_for_status()
            
            # 检测编码
            if response.encoding == 'ISO-8859-1':
                # 尝试从content-type或HTML meta标签中检测编码
                content_type = response.headers.get('content-type', '')
                if 'charset=' in content_type:
                    encoding = content_type.split('charset=')[1].split(';')[0].strip()
                    response.encoding = encoding
                else:
                    # 尝试检测中文编码
                    raw_content = response.content
                    if b'\xe4\xb8\xad' in raw_content or b'\xe5\x9b\xbd' in raw_content:  # 检测UTF-8中文
                        response.encoding = 'utf-8'
                    elif b'\xd6\xd0' in raw_content or b'\xb9\xfa' in raw_content:  # 检测GBK中文
                        response.encoding = 'gbk'
            
            # 提取文本内容
            text_content = self.extract_text_from_html(response.text)
            
            self.logger.info(f"成功爬取网站，内容长度: {len(text_content)} 字符")
            return text_content
            
        except requests.exceptions.Timeout:
            self.logger.error(f"请求超时: {url}")
            return None
        except requests.exceptions.ConnectionError:
            self.logger.error(f"连接错误: {url}")
            return None
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"HTTP错误 {e.response.status_code}: {url}")
            return None
        except Exception as e:
            self.logger.error(f"爬取网站失败 {url}: {e}")
            return None

    def process_competition(self, competition):
        """处理单个竞赛"""
        try:
            comp_id = competition.get('id')
            comp_name = competition.get('name', '未知竞赛')
            official_website = competition.get('officialWebsite')
            
            if not official_website:
                self.logger.warning(f"竞赛 {comp_name} (ID: {comp_id}) 没有官方网站")
                return False
            
            self.logger.info(f"处理竞赛: {comp_name} (ID: {comp_id})")
            
            # 爬取网站内容
            content = self.crawl_website(official_website)
            if not content:
                self.stats['failed_crawls'] += 1
                return False
            
            # 解析时间信息
            time_info = self.time_parser.get_best_times(content)
            
            if not time_info:
                self.logger.warning(f"未能从 {comp_name} 的网站中提取到时间信息")
                return False
            
            # 检查置信度
            min_confidence = 60
            registration_time = time_info.get('registration_time')
            competition_time = time_info.get('competition_time')
            
            updates_made = False
            
            # 更新报名时间
            if registration_time and registration_time.get('confidence', 0) >= min_confidence:
                success = self.html_updater.update_competition_time(
                    comp_id, registration_time=registration_time['time']
                )
                if success:
                    self.logger.info(f"更新 {comp_name} 报名时间: {registration_time['time']} (置信度: {registration_time['confidence']}%)")
                    updates_made = True
            
            # 更新竞赛时间
            if competition_time and competition_time.get('confidence', 0) >= min_confidence:
                success = self.html_updater.update_competition_time(
                    comp_id, competition_time=competition_time['time']
                )
                if success:
                    self.logger.info(f"更新 {comp_name} 竞赛时间: {competition_time['time']} (置信度: {competition_time['confidence']}%)")
                    updates_made = True
            
            if updates_made:
                self.stats['successful_updates'] += 1
                return True
            else:
                self.logger.warning(f"竞赛 {comp_name} 的时间信息置信度不足或更新失败")
                return False
                
        except Exception as e:
            self.logger.error(f"处理竞赛失败: {e}")
            self.stats['failed_crawls'] += 1
            return False

    def run(self, max_competitions=3, min_confidence=60):
        """运行爬虫"""
        self.stats['start_time'] = datetime.now()
        self.logger.info("=" * 50)
        self.logger.info("竞赛信息自动爬取更新系统启动")
        self.logger.info("=" * 50)
        
        try:
            # 加载竞赛数据
            competitions = self.html_updater.extract_competitions_data()
            if not competitions:
                self.logger.error("无法加载竞赛数据")
                return
            
            self.stats['total_competitions'] = len(competitions)
            self.logger.info(f"加载了 {len(competitions)} 个竞赛")
            
            # 筛选有官方网站的竞赛
            competitions_with_website = [
                comp for comp in competitions 
                if comp.get('officialWebsite')
            ]
            
            self.logger.info(f"其中 {len(competitions_with_website)} 个竞赛有官方网站")
            
            # 限制处理数量
            if max_competitions > 0:
                competitions_to_process = competitions_with_website[:max_competitions]
                self.logger.info(f"本次将处理前 {len(competitions_to_process)} 个竞赛")
            else:
                competitions_to_process = competitions_with_website
            
            # 处理每个竞赛
            for i, competition in enumerate(competitions_to_process, 1):
                self.logger.info(f"\n--- 处理第 {i}/{len(competitions_to_process)} 个竞赛 ---")
                
                success = self.process_competition(competition)
                self.stats['crawled_competitions'] += 1
                
                # 请求间隔
                if i < len(competitions_to_process):
                    self.logger.info("等待 3 秒后继续...")
                    time.sleep(3)
            
            # 生成报告
            self.generate_report()
            
        except Exception as e:
            self.logger.error(f"爬虫运行失败: {e}")
        finally:
            self.stats['end_time'] = datetime.now()
            self.logger.info("爬虫运行结束")

    def generate_report(self):
        """生成运行报告"""
        self.logger.info("\n" + "=" * 50)
        self.logger.info("运行报告")
        self.logger.info("=" * 50)
        
        duration = (self.stats['end_time'] or datetime.now()) - self.stats['start_time']
        
        self.logger.info(f"总竞赛数量: {self.stats['total_competitions']}")
        self.logger.info(f"已爬取竞赛: {self.stats['crawled_competitions']}")
        self.logger.info(f"成功更新: {self.stats['successful_updates']}")
        self.logger.info(f"失败次数: {self.stats['failed_crawls']}")
        self.logger.info(f"运行时长: {duration}")
        
        if self.stats['crawled_competitions'] > 0:
            success_rate = (self.stats['successful_updates'] / self.stats['crawled_competitions']) * 100
            self.logger.info(f"成功率: {success_rate:.1f}%")
    

def main():
    """主函数"""
    crawler = CompetitionCrawler()
    
    # 运行爬虫
    # max_competitions: 每次最多处理的竞赛数量（0表示处理所有）
    # min_confidence: 最低置信度阈值
    crawler.run(max_competitions=3, min_confidence=60)

if __name__ == "__main__":
    main()