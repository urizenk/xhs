#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版小红书自动化操作器
集成比特指纹浏览器，支持更智能的关键词检测和用户互动
"""

import os
import time
import random
import logging
import json
import re
from typing import Dict, List, Optional, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import (NoSuchElementException, 
                                      TimeoutException,
                                      WebDriverException)

from bit_browser_integration import BitBrowserManager, create_bit_browser_options, wait_for_browser_ready

logger = logging.getLogger(__name__)

class EnhancedXHSAutomator:
    """增强版小红书自动化操作器"""
    
    def __init__(self, bit_browser_manager: BitBrowserManager):
        """
        初始化增强版自动化操作器
        
        Args:
            bit_browser_manager: 比特指纹浏览器管理器
        """
        self.bit_manager = bit_browser_manager
        self.base_url = "https://www.xiaohongshu.com"
        
        # 加载配置
        self._load_test_configs()
        
        # 统计信息
        self.stats = {
            'total_searches': 0,
            'total_likes': 0,
            'total_comments': 0,
            'total_follows': 0,
            'keyword_matches': 0,
            'user_interactions': 0
        }
        
        logger.info("增强版小红书自动化操作器已初始化")
    
    def _load_test_configs(self):
        """加载测试配置"""
        try:
            # 加载测试动作配置
            with open('config/test_actions.json', 'r', encoding='utf-8') as f:
                self.action_config = json.load(f)
            
            # 加载测试关键词
            with open('config/test_keywords.txt', 'r', encoding='utf-8') as f:
                self.keywords = [line.strip() for line in f if line.strip()]
            
            logger.info("测试配置加载完成")
            
        except Exception as e:
            logger.error(f"加载测试配置失败: {str(e)}")
            raise
    
    def run_test_session(self, profile_mapping: Dict, test_keywords: List[str] = None) -> Dict:
        """
        运行测试会话
        
        Args:
            profile_mapping: 配置文件映射
            test_keywords: 测试关键词列表
            
        Returns:
            测试结果统计
        """
        test_keywords = test_keywords or self.keywords[:5]  # 默认测试前5个关键词
        results = {}
        
        logger.info(f"开始测试会话，配置文件数量: {len(profile_mapping)}, 关键词数量: {len(test_keywords)}")
        
        for local_profile_id in profile_mapping.keys():
            try:
                profile_result = self._run_profile_test(local_profile_id, profile_mapping, test_keywords)
                results[local_profile_id] = profile_result
                
                # 账号间延迟
                delay = random.uniform(30, 60)
                logger.info(f"账号 {local_profile_id} 测试完成，等待 {delay:.1f} 秒")
                time.sleep(delay)
                
            except Exception as e:
                logger.error(f"账号 {local_profile_id} 测试失败: {str(e)}")
                results[local_profile_id] = {'status': 'failed', 'error': str(e)}
        
        # 输出测试总结
        self._print_test_summary(results)
        return results
    
    def _run_profile_test(self, local_profile_id: str, profile_mapping: Dict, test_keywords: List[str]) -> Dict:
        """
        运行单个配置文件的测试
        
        Args:
            local_profile_id: 本地配置文件ID
            profile_mapping: 配置文件映射
            test_keywords: 测试关键词
            
        Returns:
            测试结果
        """
        logger.info(f"开始测试账号: {local_profile_id}")
        
        # 启动浏览器会话
        browser_info = self.bit_manager.start_browser_session(profile_mapping, local_profile_id)
        if not browser_info:
            raise Exception("启动浏览器会话失败")
        
        driver = None
        try:
            # 等待浏览器就绪
            debug_port = browser_info['debug_port']
            if not wait_for_browser_ready(debug_port, timeout=30):
                raise Exception("浏览器未就绪")
            
            # 连接到浏览器
            options = create_bit_browser_options(debug_port)
            driver = webdriver.Chrome(options=options)
            
            # 注入反检测脚本
            self._inject_stealth_scripts(driver)
            
            # 执行测试流程
            result = self._execute_test_workflow(driver, local_profile_id, test_keywords)
            
            logger.info(f"账号 {local_profile_id} 测试成功完成")
            return result
            
        except Exception as e:
            logger.error(f"账号 {local_profile_id} 测试执行失败: {str(e)}")
            raise
            
        finally:
            if driver:
                driver.quit()
            self.bit_manager.stop_browser_session(local_profile_id)
    
    def _inject_stealth_scripts(self, driver):
        """注入反检测脚本"""
        try:
            # 基础反检测脚本
            stealth_script = """
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            
            Object.defineProperty(navigator, 'languages', {
                get: () => ['zh-CN', 'zh', 'en'],
            });
            
            window.chrome = {
                runtime: {},
            };
            
            Object.defineProperty(navigator, 'permissions', {
                get: () => ({
                    query: () => Promise.resolve({ state: 'granted' }),
                }),
            });
            """
            
            driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': stealth_script
            })
            
            logger.debug("反检测脚本注入成功")
            
        except Exception as e:
            logger.warning(f"反检测脚本注入失败: {str(e)}")
    
    def _execute_test_workflow(self, driver, profile_id: str, test_keywords: List[str]) -> Dict:
        """
        执行测试工作流
        
        Args:
            driver: WebDriver实例
            profile_id: 配置文件ID
            test_keywords: 测试关键词
            
        Returns:
            测试结果
        """
        result = {
            'status': 'success',
            'profile_id': profile_id,
            'keywords_tested': [],
            'interactions': {
                'likes': 0,
                'comments': 0,
                'follows': 0,
                'keyword_matches': 0
            },
            'errors': []
        }
        
        try:
            # 1. 打开小红书首页
            self._navigate_to_xiaohongshu(driver)
            
            # 2. 检查登录状态
            if not self._check_login_status(driver):
                result['errors'].append("需要手动登录")
                # 等待用户手动登录
                input("请在浏览器中完成登录，然后按回车继续...")
            
            # 3. 测试推荐页互动
            recommend_result = self._test_recommend_page_interaction(driver, profile_id)
            result['interactions']['likes'] += recommend_result.get('likes', 0)
            result['interactions']['comments'] += recommend_result.get('comments', 0)
            result['interactions']['follows'] += recommend_result.get('follows', 0)
            
            # 4. 测试关键词搜索和互动
            for keyword in test_keywords[:3]:  # 限制测试关键词数量
                try:
                    keyword_result = self._test_keyword_interaction(driver, keyword, profile_id)
                    result['keywords_tested'].append(keyword)
                    result['interactions']['likes'] += keyword_result.get('likes', 0)
                    result['interactions']['comments'] += keyword_result.get('comments', 0)
                    result['interactions']['follows'] += keyword_result.get('follows', 0)
                    result['interactions']['keyword_matches'] += keyword_result.get('keyword_matches', 0)
                    
                    # 关键词间延迟
                    time.sleep(random.uniform(20, 40))
                    
                except Exception as e:
                    error_msg = f"关键词 {keyword} 测试失败: {str(e)}"
                    result['errors'].append(error_msg)
                    logger.error(error_msg)
            
            # 5. 更新统计
            self._update_stats(result['interactions'])
            
        except Exception as e:
            result['status'] = 'failed'
            result['error'] = str(e)
            logger.error(f"测试工作流执行失败: {str(e)}")
        
        return result
    
    def _navigate_to_xiaohongshu(self, driver):
        """导航到小红书网站"""
        try:
            driver.get(self.base_url)
            
            # 等待页面加载
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 随机延迟
            time.sleep(random.uniform(3, 6))
            logger.info("成功导航到小红书网站")
            
        except Exception as e:
            logger.error(f"导航到小红书失败: {str(e)}")
            raise
    
    def _check_login_status(self, driver) -> bool:
        """检查登录状态"""
        try:
            # 查找登录相关元素
            login_indicators = [
                '//div[contains(@class, "login")]',
                '//button[contains(text(), "登录")]',
                '//a[contains(text(), "登录")]'
            ]
            
            for indicator in login_indicators:
                try:
                    element = driver.find_element(By.XPATH, indicator)
                    if element.is_displayed():
                        logger.warning("检测到未登录状态")
                        return False
                except NoSuchElementException:
                    continue
            
            # 查找用户头像或用户信息
            user_indicators = [
                '//div[contains(@class, "avatar")]',
                '//div[contains(@class, "user-info")]',
                '//img[contains(@class, "avatar")]'
            ]
            
            for indicator in user_indicators:
                try:
                    element = driver.find_element(By.XPATH, indicator)
                    if element.is_displayed():
                        logger.info("检测到已登录状态")
                        return True
                except NoSuchElementException:
                    continue
            
            logger.info("登录状态检查通过")
            return True
            
        except Exception as e:
            logger.warning(f"登录状态检查异常: {str(e)}")
            return True  # 默认认为已登录
    
    def _test_recommend_page_interaction(self, driver, profile_id: str) -> Dict:
        """测试推荐页互动"""
        result = {'likes': 0, 'comments': 0, 'follows': 0}
        
        try:
            logger.info(f"开始测试推荐页互动: {profile_id}")
            
            # 导航到推荐页
            try:
                recommend_btn = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, '//div[contains(text(), "推荐") or contains(text(), "发现")]'))
                )
                recommend_btn.click()
                time.sleep(random.uniform(2, 4))
            except:
                logger.info("已在推荐页或无需切换")
            
            # 滚动加载更多内容
            self._scroll_page(driver, scrolls=3)
            
            # 获取笔记元素
            notes = self._get_note_elements(driver)
            if not notes:
                logger.warning("推荐页未找到笔记")
                return result
            
            # 随机选择笔记进行互动
            selected_notes = random.sample(notes, min(3, len(notes)))
            
            for note in selected_notes:
                try:
                    # 检查笔记内容是否包含关键词
                    if self._note_contains_keywords(note):
                        interactions = self._interact_with_note(driver, note, profile_id, mode='recommend')
                        result['likes'] += interactions.get('liked', 0)
                        result['comments'] += interactions.get('commented', 0)
                        result['follows'] += interactions.get('followed', 0)
                    
                    # 互动间延迟
                    time.sleep(random.uniform(5, 10))
                    
                except Exception as e:
                    logger.warning(f"推荐页笔记互动失败: {str(e)}")
            
            logger.info(f"推荐页互动完成: {result}")
            
        except Exception as e:
            logger.error(f"推荐页互动测试失败: {str(e)}")
        
        return result
    
    def _test_keyword_interaction(self, driver, keyword: str, profile_id: str) -> Dict:
        """测试关键词搜索和互动"""
        result = {'likes': 0, 'comments': 0, 'follows': 0, 'keyword_matches': 0}
        
        try:
            logger.info(f"开始测试关键词互动: {keyword}")
            
            # 执行搜索
            if not self._search_keyword(driver, keyword):
                logger.error(f"关键词搜索失败: {keyword}")
                return result
            
            # 等待搜索结果加载
            time.sleep(random.uniform(3, 6))
            
            # 获取搜索结果笔记
            notes = self._get_note_elements(driver)
            if not notes:
                logger.warning(f"关键词 {keyword} 搜索无结果")
                return result
            
            # 分析笔记内容，寻找包含目标关键词的笔记
            target_notes = []
            for note in notes[:10]:  # 检查前10条笔记
                if self._note_contains_target_keywords(note, keyword):
                    target_notes.append(note)
                    result['keyword_matches'] += 1
            
            logger.info(f"关键词 {keyword} 匹配笔记数: {len(target_notes)}")
            
            # 对匹配的笔记进行互动
            selected_notes = target_notes[:3] if target_notes else notes[:2]
            
            for note in selected_notes:
                try:
                    interactions = self._interact_with_note(driver, note, profile_id, mode='search', keyword=keyword)
                    result['likes'] += interactions.get('liked', 0)
                    result['comments'] += interactions.get('commented', 0)
                    result['follows'] += interactions.get('followed', 0)
                    
                    # 互动间延迟
                    time.sleep(random.uniform(8, 15))
                    
                except Exception as e:
                    logger.warning(f"关键词笔记互动失败: {str(e)}")
            
            logger.info(f"关键词 {keyword} 互动完成: {result}")
            
        except Exception as e:
            logger.error(f"关键词互动测试失败: {str(e)}")
        
        return result
    
    def _search_keyword(self, driver, keyword: str) -> bool:
        """执行关键词搜索"""
        try:
            # 查找搜索框
            search_selectors = [
                '//input[@placeholder="搜索"]',
                '//input[contains(@class, "search")]',
                '//input[@type="search"]'
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    search_box = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    if search_box.is_displayed():
                        break
                except:
                    continue
            
            if not search_box:
                logger.error("未找到搜索框")
                return False
            
            # 清空搜索框
            search_box.clear()
            time.sleep(0.5)
            
            # 模拟人类输入
            self._human_type(search_box, keyword)
            
            # 提交搜索
            search_box.send_keys(Keys.ENTER)
            
            logger.info(f"搜索关键词: {keyword}")
            return True
            
        except Exception as e:
            logger.error(f"搜索关键词失败 {keyword}: {str(e)}")
            return False
    
    def _get_note_elements(self, driver) -> List:
        """获取笔记元素列表"""
        try:
            # 多种笔记元素选择器
            note_selectors = [
                '//div[contains(@class, "note-item")]',
                '//a[contains(@class, "cover")]',
                '//div[contains(@class, "feeds-item")]',
                '//section[contains(@class, "note")]'
            ]
            
            for selector in note_selectors:
                try:
                    notes = driver.find_elements(By.XPATH, selector)
                    if notes:
                        logger.debug(f"找到 {len(notes)} 个笔记元素")
                        return notes
                except:
                    continue
            
            logger.warning("未找到笔记元素")
            return []
            
        except Exception as e:
            logger.error(f"获取笔记元素失败: {str(e)}")
            return []
    
    def _note_contains_keywords(self, note_element) -> bool:
        """检查笔记是否包含关键词"""
        try:
            note_text = note_element.text.lower()
            # 检查是否包含基础关键词
            basic_keywords = ['推荐', '好用', '种草', '分享', '测评']
            return any(keyword in note_text for keyword in basic_keywords)
        except:
            return False
    
    def _note_contains_target_keywords(self, note_element, target_keyword: str) -> bool:
        """检查笔记是否包含目标关键词"""
        try:
            note_text = note_element.text.lower()
            target_keyword = target_keyword.lower()
            
            # 直接匹配
            if target_keyword in note_text:
                return True
            
            # 相关词匹配
            related_words = {
                '美妆': ['化妆', '彩妆', '美容'],
                '护肤': ['面膜', '精华', '乳液'],
                '穿搭': ['搭配', '时尚', '服装'],
                '减肥': ['瘦身', '健身', '塑形']
            }
            
            if target_keyword in related_words:
                return any(word in note_text for word in related_words[target_keyword])
            
            return False
            
        except Exception as e:
            logger.debug(f"关键词匹配检查失败: {str(e)}")
            return False
    
    def _interact_with_note(self, driver, note_element, profile_id: str, mode: str = 'search', keyword: str = None) -> Dict:
        """与笔记进行互动"""
        result = {'liked': 0, 'commented': 0, 'followed': 0}
        
        try:
            # 点击笔记进入详情页
            original_window = driver.current_window_handle
            
            # 找到笔记链接
            note_link = note_element.find_element(By.TAG_NAME, 'a')
            note_url = note_link.get_attribute('href')
            
            # 新窗口打开
            driver.execute_script(f"window.open('{note_url}');")
            driver.switch_to.window(driver.window_handles[-1])
            
            # 等待页面加载
            time.sleep(random.uniform(3, 6))
            
            # 执行互动操作
            if random.choice([True, False]):  # 50% 概率点赞
                if self._like_note(driver):
                    result['liked'] = 1
            
            if random.choice([True, False, False]):  # 33% 概率评论
                if self._comment_on_note(driver, mode, keyword):
                    result['commented'] = 1
            
            if random.choice([True, False, False, False]):  # 25% 概率关注
                if self._follow_author(driver):
                    result['followed'] = 1
            
            # 检查评论区是否有目标关键词，进行用户互动
            self._interact_with_comments(driver, keyword)
            
            # 关闭当前窗口，返回原窗口
            driver.close()
            driver.switch_to.window(original_window)
            
            logger.debug(f"笔记互动完成: {result}")
            
        except Exception as e:
            logger.warning(f"笔记互动失败: {str(e)}")
            # 确保返回原窗口
            try:
                if len(driver.window_handles) > 1:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
            except:
                pass
        
        return result
    
    def _like_note(self, driver) -> bool:
        """点赞笔记"""
        try:
            like_selectors = [
                '//div[contains(@class, "like") and not(contains(@class, "liked"))]',
                '//button[contains(@class, "like")]',
                '//span[contains(@class, "like")]'
            ]
            
            for selector in like_selectors:
                try:
                    like_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    like_btn.click()
                    time.sleep(random.uniform(1, 2))
                    logger.debug("点赞成功")
                    return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.debug(f"点赞失败: {str(e)}")
            return False
    
    def _comment_on_note(self, driver, mode: str, keyword: str = None) -> bool:
        """评论笔记"""
        try:
            # 查找评论框
            comment_selectors = [
                '//textarea[contains(@placeholder, "说点什么")]',
                '//textarea[contains(@class, "comment")]',
                '//input[contains(@placeholder, "评论")]'
            ]
            
            comment_box = None
            for selector in comment_selectors:
                try:
                    comment_box = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    if comment_box.is_displayed():
                        break
                except:
                    continue
            
            if not comment_box:
                return False
            
            # 选择评论内容
            comment_text = self._get_comment_text(mode, keyword)
            
            # 输入评论
            comment_box.click()
            time.sleep(random.uniform(1, 2))
            self._human_type(comment_box, comment_text)
            
            # 查找发布按钮
            submit_selectors = [
                '//button[contains(text(), "发布")]',
                '//button[contains(text(), "发送")]',
                '//div[contains(@class, "submit")]'
            ]
            
            for selector in submit_selectors:
                try:
                    submit_btn = driver.find_element(By.XPATH, selector)
                    if submit_btn.is_enabled():
                        submit_btn.click()
                        time.sleep(random.uniform(2, 4))
                        logger.debug(f"评论成功: {comment_text}")
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.debug(f"评论失败: {str(e)}")
            return False
    
    def _follow_author(self, driver) -> bool:
        """关注作者"""
        try:
            follow_selectors = [
                '//button[contains(text(), "关注") and not(contains(text(), "已关注"))]',
                '//div[contains(@class, "follow") and not(contains(@class, "followed"))]'
            ]
            
            for selector in follow_selectors:
                try:
                    follow_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    follow_btn.click()
                    time.sleep(random.uniform(1, 2))
                    logger.debug("关注成功")
                    return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.debug(f"关注失败: {str(e)}")
            return False
    
    def _interact_with_comments(self, driver, target_keyword: str = None):
        """与评论区用户互动"""
        try:
            if not target_keyword:
                return
            
            # 滚动到评论区
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            # 查找评论
            comment_selectors = [
                '//div[contains(@class, "comment-item")]',
                '//div[contains(@class, "comment")]'
            ]
            
            comments = []
            for selector in comment_selectors:
                try:
                    comments = driver.find_elements(By.XPATH, selector)
                    if comments:
                        break
                except:
                    continue
            
            if not comments:
                return
            
            # 查找包含关键词的评论
            target_comments = []
            for comment in comments[:10]:  # 检查前10条评论
                try:
                    comment_text = comment.text.lower()
                    if target_keyword.lower() in comment_text:
                        target_comments.append(comment)
                except:
                    continue
            
            logger.debug(f"找到 {len(target_comments)} 条包含关键词的评论")
            
            # 对目标评论进行互动
            for comment in target_comments[:2]:  # 最多互动2条
                try:
                    # 点赞评论
                    like_btn = comment.find_element(By.XPATH, './/span[contains(@class, "like")]')
                    if like_btn:
                        like_btn.click()
                        time.sleep(random.uniform(1, 2))
                        logger.debug("评论点赞成功")
                    
                    # 回复评论
                    if random.choice([True, False]):
                        reply_btn = comment.find_element(By.XPATH, './/span[contains(text(), "回复")]')
                        if reply_btn:
                            reply_btn.click()
                            time.sleep(1)
                            # 这里可以添加回复逻辑
                            
                except:
                    continue
            
        except Exception as e:
            logger.debug(f"评论区互动失败: {str(e)}")
    
    def _get_comment_text(self, mode: str, keyword: str = None) -> str:
        """获取评论文本"""
        try:
            if mode == 'search' and keyword:
                # 根据关键词类别选择评论
                for category, comments in self.action_config['comments_by_category'].items():
                    if category in keyword:
                        comment = random.choice(comments)
                        # 有时添加艾特用户
                        if random.choice([True, False, False]):
                            at_user = random.choice(self.action_config['at_users'])
                            comment = f"{comment} {at_user}"
                        return comment
            
            # 默认通用评论
            all_comments = []
            for comments in self.action_config['comments_by_category'].values():
                all_comments.extend(comments)
            
            comment = random.choice(all_comments)
            
            # 随机添加艾特用户
            if random.choice([True, False, False, False]):  # 25% 概率
                at_user = random.choice(self.action_config['at_users'])
                comment = f"{comment} {at_user}"
            
            return comment
            
        except Exception as e:
            logger.debug(f"获取评论文本失败: {str(e)}")
            return "内容很不错，学到了！"
    
    def _human_type(self, element, text: str):
        """模拟人类输入"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
    
    def _scroll_page(self, driver, scrolls: int = 3):
        """滚动页面"""
        for i in range(scrolls):
            driver.execute_script("window.scrollBy(0, window.innerHeight);")
            time.sleep(random.uniform(1, 3))
    
    def _update_stats(self, interactions: Dict):
        """更新统计信息"""
        self.stats['total_likes'] += interactions.get('likes', 0)
        self.stats['total_comments'] += interactions.get('comments', 0)
        self.stats['total_follows'] += interactions.get('follows', 0)
        self.stats['keyword_matches'] += interactions.get('keyword_matches', 0)
    
    def _print_test_summary(self, results: Dict):
        """打印测试总结"""
        print("\n" + "="*60)
        print("📊 小红书自动化测试总结")
        print("="*60)
        
        total_accounts = len(results)
        successful_accounts = sum(1 for r in results.values() if r.get('status') == 'success')
        
        print(f"🔢 测试账号数量: {total_accounts}")
        print(f"✅ 成功账号数量: {successful_accounts}")
        print(f"📈 成功率: {successful_accounts/total_accounts*100:.1f}%")
        
        total_interactions = {
            'likes': sum(r.get('interactions', {}).get('likes', 0) for r in results.values()),
            'comments': sum(r.get('interactions', {}).get('comments', 0) for r in results.values()),
            'follows': sum(r.get('interactions', {}).get('follows', 0) for r in results.values()),
            'keyword_matches': sum(r.get('interactions', {}).get('keyword_matches', 0) for r in results.values())
        }
        
        print(f"\n💫 总互动统计:")
        print(f"   👍 点赞数: {total_interactions['likes']}")
        print(f"   💬 评论数: {total_interactions['comments']}")
        print(f"   👥 关注数: {total_interactions['follows']}")
        print(f"   🎯 关键词匹配: {total_interactions['keyword_matches']}")
        
        print(f"\n📝 详细结果:")
        for profile_id, result in results.items():
            status_icon = "✅" if result.get('status') == 'success' else "❌"
            print(f"   {status_icon} {profile_id}: {result.get('status', 'unknown')}")
            if result.get('keywords_tested'):
                print(f"      测试关键词: {', '.join(result['keywords_tested'])}")
        
        print("="*60)
        print("🎉 测试完成！")