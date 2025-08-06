#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接浏览器连接测试 - 不依赖比特指纹浏览器API
使用标准Chrome浏览器进行测试
"""

import os
import time
import random
import logging
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

class DirectXHSAutomator:
    """直接浏览器小红书自动化测试"""
    
    def __init__(self):
        self.base_url = "https://www.xiaohongshu.com"
        self.test_keywords = ["美妆", "护肤", "穿搭"]
        self.comments = [
            "内容很不错，学到了！",
            "这个推荐很实用，谢谢分享",
            "看起来效果不错，收藏了！",
            "请问这个在哪里买的？",
            "博主分享得很详细，关注了！"
        ]
    
    def create_driver(self, profile_name="test_profile"):
        """创建Chrome浏览器实例"""
        try:
            options = webdriver.ChromeOptions()
            
            # 设置用户数据目录（模拟不同用户）
            user_data_dir = os.path.join(os.getcwd(), "browser_profiles", profile_name)
            options.add_argument(f"--user-data-dir={user_data_dir}")
            
            # 反检测设置
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # 其他设置
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            
            driver = webdriver.Chrome(options=options)
            
            # 注入反检测脚本
            driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                '''
            })
            
            logger.info(f"浏览器创建成功: {profile_name}")
            return driver
            
        except Exception as e:
            logger.error(f"浏览器创建失败: {str(e)}")
            raise
    
    def test_basic_functionality(self):
        """测试基础功能"""
        print("🚀 开始基础功能测试...")
        
        driver = None
        try:
            # 创建浏览器
            driver = self.create_driver("test_account_1")
            
            # 打开小红书
            print("📱 打开小红书网站...")
            driver.get(self.base_url)
            time.sleep(3)
            
            # 检查页面是否加载成功
            if "小红书" in driver.title:
                print("✅ 网站加载成功")
            else:
                print("❌ 网站加载失败")
                return False
            
            # 检查是否需要登录
            login_needed = self._check_login_required(driver)
            if login_needed:
                print("⚠️  需要手动登录")
                input("请在浏览器中完成登录，然后按回车继续...")
            
            # 测试搜索功能
            success = self._test_search(driver, "美妆")
            if success:
                print("✅ 搜索功能测试成功")
            else:
                print("❌ 搜索功能测试失败")
            
            # 测试基本互动
            self._test_basic_interactions(driver)
            
            print("🎉 基础功能测试完成！")
            return True
            
        except Exception as e:
            print(f"❌ 测试失败: {str(e)}")
            return False
            
        finally:
            if driver:
                input("按回车关闭浏览器...")
                driver.quit()
    
    def _check_login_required(self, driver):
        """检查是否需要登录"""
        try:
            # 查找登录相关元素
            login_elements = driver.find_elements(By.XPATH, '//button[contains(text(), "登录")]')
            return len(login_elements) > 0
        except:
            return False
    
    def _test_search(self, driver, keyword):
        """测试搜索功能"""
        try:
            print(f"🔍 测试搜索关键词: {keyword}")
            
            # 查找搜索框
            search_box = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//input[@placeholder="搜索"]'))
            )
            
            # 输入关键词
            search_box.clear()
            time.sleep(1)
            search_box.send_keys(keyword)
            search_box.send_keys(Keys.ENTER)
            
            # 等待搜索结果
            time.sleep(5)
            
            # 检查是否有搜索结果
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")]')
            
            if notes:
                print(f"✅ 找到 {len(notes)} 个搜索结果")
                return True
            else:
                print("❌ 未找到搜索结果")
                return False
                
        except Exception as e:
            print(f"❌ 搜索测试失败: {str(e)}")
            return False
    
    def _test_basic_interactions(self, driver):
        """测试基本互动功能"""
        try:
            print("💬 测试基本互动功能...")
            
            # 获取笔记列表
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")]')
            
            if not notes:
                print("❌ 未找到可互动的笔记")
                return
            
            # 选择第一个笔记进行测试
            first_note = notes[0]
            
            # 尝试点击笔记
            try:
                note_link = first_note.find_element(By.TAG_NAME, 'a')
                note_url = note_link.get_attribute('href')
                
                # 在新窗口打开
                driver.execute_script(f"window.open('{note_url}');")
                driver.switch_to.window(driver.window_handles[-1])
                
                time.sleep(3)
                
                print("✅ 成功打开笔记详情页")
                
                # 测试点赞功能
                self._test_like(driver)
                
                # 测试评论功能
                self._test_comment(driver)
                
                # 关闭窗口
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                
            except Exception as e:
                print(f"⚠️  笔记互动测试异常: {str(e)}")
                
        except Exception as e:
            print(f"❌ 互动功能测试失败: {str(e)}")
    
    def _test_like(self, driver):
        """测试点赞功能"""
        try:
            # 查找点赞按钮
            like_selectors = [
                '//div[contains(@class, "like")]',
                '//button[contains(@class, "like")]',
                '//span[contains(@class, "like")]'
            ]
            
            for selector in like_selectors:
                try:
                    like_btn = driver.find_element(By.XPATH, selector)
                    if like_btn.is_displayed():
                        like_btn.click()
                        print("✅ 点赞功能测试成功")
                        time.sleep(2)
                        return
                except:
                    continue
                    
            print("⚠️  未找到点赞按钮")
            
        except Exception as e:
            print(f"⚠️  点赞测试异常: {str(e)}")
    
    def _test_comment(self, driver):
        """测试评论功能"""
        try:
            # 查找评论框
            comment_selectors = [
                '//textarea[contains(@placeholder, "说点什么")]',
                '//textarea[contains(@class, "comment")]',
                '//input[contains(@placeholder, "评论")]'
            ]
            
            for selector in comment_selectors:
                try:
                    comment_box = driver.find_element(By.XPATH, selector)
                    if comment_box.is_displayed():
                        # 输入评论
                        comment_text = random.choice(self.comments)
                        comment_box.click()
                        time.sleep(1)
                        comment_box.send_keys(comment_text)
                        
                        print(f"✅ 评论输入成功: {comment_text}")
                        time.sleep(2)
                        
                        # 这里不实际发布评论，只是测试输入
                        comment_box.clear()
                        return
                except:
                    continue
                    
            print("⚠️  未找到评论框")
            
        except Exception as e:
            print(f"⚠️  评论测试异常: {str(e)}")

def main():
    """主函数"""
    print("🤖 小红书直接浏览器测试")
    print("=" * 50)
    
    try:
        automator = DirectXHSAutomator()
        automator.test_basic_functionality()
        
    except Exception as e:
        print(f"❌ 程序异常: {str(e)}")
    
    print("\n🎉 测试完成！")

if __name__ == "__main__":
    main()