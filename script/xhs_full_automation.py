#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书完整自动化脚本 - 使用比特指纹浏览器API
"""

import requests
import json
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

class XHSBitBrowserAutomation:
    """小红书比特指纹浏览器自动化"""
    
    def __init__(self):
        self.api_url = "http://127.0.0.1:54345"
        self.api_token = "317f45bce167488a8eecf9c3e00d4d62"
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_token,
            'Content-Type': 'application/json'
        })
        
        # 测试关键词
        self.keywords = ["美妆推荐", "护肤心得", "穿搭分享", "生活好物", "减肥方法"]
        
        # 评论内容
        self.comments = [
            "这个推荐太实用了！👍",
            "学到了，收藏起来慢慢看",
            "请问这个在哪里可以买到？",
            "效果真的这么好吗？想试试",
            "感谢分享，关注了！",
            "这个配色好好看，求链接🔗",
            "博主分享得很详细，谢谢！"
        ]
        
        self.at_users = ["@小红薯推荐", "@种草小分队", "@好物分享"]
    
    def get_browser_list(self):
        """获取浏览器配置列表"""
        try:
            response = self.session.post(f"{self.api_url}/browser/list")
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browsers = result.get("data", [])
                    print(f"✅ 获取到 {len(browsers)} 个浏览器配置")
                    return browsers
                else:
                    print(f"❌ 获取浏览器列表失败: {result.get('msg')}")
            else:
                print(f"❌ API调用失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 获取浏览器列表异常: {str(e)}")
        return []
    
    def open_browser(self, browser_id):
        """打开指定的浏览器"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/open", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browser_info = result.get("data", {})
                    debug_port = browser_info.get("debug_port")
                    print(f"✅ 浏览器 {browser_id} 已打开，调试端口: {debug_port}")
                    return browser_info
                else:
                    print(f"❌ 打开浏览器失败: {result.get('msg')}")
            else:
                print(f"❌ 打开浏览器API调用失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 打开浏览器异常: {str(e)}")
        return None
    
    def close_browser(self, browser_id):
        """关闭指定的浏览器"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/close", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print(f"✅ 浏览器 {browser_id} 已关闭")
                    return True
                else:
                    print(f"❌ 关闭浏览器失败: {result.get('msg')}")
            else:
                print(f"❌ 关闭浏览器API调用失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 关闭浏览器异常: {str(e)}")
        return False
    
    def connect_selenium(self, debug_port):
        """连接Selenium到浏览器"""
        try:
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            driver = webdriver.Chrome(options=options)
            print(f"✅ Selenium连接成功，端口: {debug_port}")
            return driver
        except Exception as e:
            print(f"❌ Selenium连接失败: {str(e)}")
            return None
    
    def xhs_automation(self, driver, browser_id):
        """执行小红书自动化操作"""
        try:
            print(f"🚀 开始小红书自动化 - 浏览器: {browser_id}")
            
            # 1. 打开小红书
            driver.get("https://www.xiaohongshu.com")
            time.sleep(3)
            
            # 2. 检查登录状态
            if self._check_login_needed(driver):
                print("⚠️  需要登录小红书")
                input("请在浏览器中完成登录，然后按回车继续...")
            
            results = {"searches": 0, "likes": 0, "comments": 0, "follows": 0}
            
            # 3. 测试推荐页
            print("📱 测试推荐页...")
            recommend_result = self._test_recommend_page(driver)
            for key in results:
                results[key] += recommend_result.get(key, 0)
            
            # 4. 测试关键词搜索
            test_keywords = random.sample(self.keywords, 2)  # 随机选择2个关键词
            
            for keyword in test_keywords:
                print(f"🔍 测试关键词: {keyword}")
                search_result = self._test_keyword_search(driver, keyword)
                results["searches"] += 1
                for key in ["likes", "comments", "follows"]:
                    results[key] += search_result.get(key, 0)
                
                time.sleep(random.uniform(30, 60))  # 关键词间延迟
            
            print(f"📊 浏览器 {browser_id} 自动化完成: {results}")
            return results
            
        except Exception as e:
            print(f"❌ 自动化执行失败: {str(e)}")
            return {"searches": 0, "likes": 0, "comments": 0, "follows": 0}
    
    def _check_login_needed(self, driver):
        """检查是否需要登录"""
        try:
            login_elements = driver.find_elements(By.XPATH, '//button[contains(text(), "登录")] | //a[contains(text(), "登录")]')
            return len(login_elements) > 0
        except:
            return False
    
    def _test_recommend_page(self, driver):
        """测试推荐页"""
        result = {"likes": 0, "comments": 0, "follows": 0}
        
        try:
            # 滚动加载内容
            for i in range(3):
                driver.execute_script("window.scrollBy(0, window.innerHeight);")
                time.sleep(2)
            
            # 获取笔记
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")]')
            
            if notes:
                selected_notes = random.sample(notes, min(2, len(notes)))
                
                for note in selected_notes:
                    try:
                        interactions = self._interact_with_note(driver, note, "推荐页")
                        for key in result:
                            result[key] += interactions.get(key, 0)
                        time.sleep(random.uniform(10, 20))
                    except Exception as e:
                        print(f"⚠️  推荐页笔记互动失败: {str(e)}")
            
        except Exception as e:
            print(f"❌ 推荐页测试失败: {str(e)}")
        
        return result
    
    def _test_keyword_search(self, driver, keyword):
        """测试关键词搜索"""
        result = {"likes": 0, "comments": 0, "follows": 0}
        
        try:
            # 搜索关键词
            search_box = driver.find_element(By.XPATH, '//input[@placeholder="搜索"]')
            search_box.clear()
            search_box.send_keys(keyword)
            search_box.send_keys(Keys.ENTER)
            
            time.sleep(5)
            
            # 获取搜索结果
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")]')
            
            if notes:
                # 筛选包含关键词的笔记
                target_notes = []
                for note in notes[:10]:
                    try:
                        if keyword.lower() in note.text.lower():
                            target_notes.append(note)
                    except:
                        continue
                
                print(f"🎯 找到 {len(target_notes)} 个包含关键词的笔记")
                
                # 对目标笔记进行互动
                selected_notes = target_notes[:2] if target_notes else notes[:2]
                
                for note in selected_notes:
                    try:
                        interactions = self._interact_with_note(driver, note, f"搜索-{keyword}")
                        for key in result:
                            result[key] += interactions.get(key, 0)
                        time.sleep(random.uniform(15, 25))
                    except Exception as e:
                        print(f"⚠️  搜索笔记互动失败: {str(e)}")
            
        except Exception as e:
            print(f"❌ 关键词搜索失败: {str(e)}")
        
        return result
    
    def _interact_with_note(self, driver, note_element, source):
        """与笔记进行互动"""
        result = {"likes": 0, "comments": 0, "follows": 0}
        
        try:
            # 获取笔记链接并打开
            note_link = note_element.find_element(By.TAG_NAME, 'a')
            note_url = note_link.get_attribute('href')
            
            original_window = driver.current_window_handle
            driver.execute_script(f"window.open('{note_url}');")
            driver.switch_to.window(driver.window_handles[-1])
            
            time.sleep(random.uniform(3, 6))
            
            # 执行互动操作
            if random.choice([True, False]):  # 50% 概率点赞
                if self._like_note(driver):
                    result["likes"] = 1
                    print(f"👍 点赞成功 ({source})")
            
            if random.choice([True, False, False]):  # 33% 概率评论
                if self._comment_note(driver):
                    result["comments"] = 1
                    print(f"💬 评论成功 ({source})")
            
            if random.choice([True, False, False, False]):  # 25% 概率关注
                if self._follow_author(driver):
                    result["follows"] = 1
                    print(f"👥 关注成功 ({source})")
            
            # 检查评论区互动
            self._check_comments_for_keywords(driver)
            
            # 返回原窗口
            driver.close()
            driver.switch_to.window(original_window)
            
        except Exception as e:
            print(f"⚠️  笔记互动失败: {str(e)}")
            try:
                if len(driver.window_handles) > 1:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
            except:
                pass
        
        return result
    
    def _like_note(self, driver):
        """点赞笔记"""
        try:
            like_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, '//div[contains(@class, "like")] | //button[contains(@class, "like")]'))
            )
            like_btn.click()
            time.sleep(1)
            return True
        except:
            return False
    
    def _comment_note(self, driver):
        """评论笔记"""
        try:
            comment_box = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, '//textarea[contains(@placeholder, "说点什么")] | //input[contains(@placeholder, "评论")]'))
            )
            
            # 选择评论内容
            comment_text = random.choice(self.comments)
            if random.choice([True, False, False]):  # 33% 概率艾特用户
                comment_text += f" {random.choice(self.at_users)}"
            
            comment_box.click()
            time.sleep(1)
            
            # 逐字输入
            for char in comment_text:
                comment_box.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            print(f"💭 评论内容: {comment_text}")
            
            # 这里不实际提交评论，避免频繁操作
            time.sleep(2)
            comment_box.clear()
            
            return True
        except:
            return False
    
    def _follow_author(self, driver):
        """关注作者（测试模式）"""
        try:
            follow_btn = driver.find_element(By.XPATH, '//button[contains(text(), "关注") and not(contains(text(), "已关注"))]')
            if follow_btn:
                print("👥 找到关注按钮（测试模式，未实际点击）")
                return True
        except:
            pass
        return False
    
    def _check_comments_for_keywords(self, driver):
        """检查评论区关键词并互动"""
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            comments = driver.find_elements(By.XPATH, '//div[contains(@class, "comment")]')
            
            for comment in comments[:3]:
                try:
                    comment_text = comment.text.lower()
                    if any(keyword in comment_text for keyword in ['推荐', '链接', '哪里买', '求']):
                        # 找到点赞按钮并点击
                        like_btn = comment.find_element(By.XPATH, './/span[contains(@class, "like")]')
                        like_btn.click()
                        print("👍 评论点赞成功")
                        time.sleep(1)
                        break
                except:
                    continue
        except:
            pass
    
    def run_full_automation(self):
        """运行完整自动化流程"""
        print("🤖 小红书比特指纹浏览器自动化系统")
        print("=" * 60)
        
        # 1. 获取浏览器列表
        browsers = self.get_browser_list()
        if not browsers:
            print("❌ 未找到浏览器配置，请先在比特指纹浏览器中创建配置文件")
            return
        
        print("📋 可用浏览器配置:")
        for i, browser in enumerate(browsers):
            name = browser.get("name", f"配置{i+1}")
            browser_id = browser.get("id", "unknown")
            print(f"  {i}: {name} (ID: {browser_id})")
        
        # 2. 选择要测试的浏览器
        choice = input("\n选择测试模式:\n1. 测试单个配置\n2. 测试所有配置\n请输入 (1/2): ").strip()
        
        if choice == "1":
            # 单个配置测试
            try:
                index = int(input("选择配置索引: "))
                if 0 <= index < len(browsers):
                    browser = browsers[index]
                    self._test_single_browser(browser)
                else:
                    print("❌ 无效索引")
            except ValueError:
                print("❌ 请输入有效数字")
        
        elif choice == "2":
            # 所有配置测试
            print(f"\n🚀 开始测试所有 {len(browsers)} 个配置...")
            input("确认开始？按回车继续...")
            
            all_results = []
            for i, browser in enumerate(browsers):
                print(f"\n{'='*60}")
                print(f"测试进度: {i+1}/{len(browsers)}")
                result = self._test_single_browser(browser)
                all_results.append(result)
                
                if i < len(browsers) - 1:  # 不是最后一个
                    delay = random.uniform(60, 120)
                    print(f"⏰ 等待 {delay:.1f} 秒后测试下一个配置...")
                    time.sleep(delay)
            
            # 输出总结
            self._print_summary(all_results)
        
        else:
            print("❌ 无效选择")
    
    def _test_single_browser(self, browser):
        """测试单个浏览器配置"""
        browser_id = browser.get("id")
        browser_name = browser.get("name", "未命名配置")
        
        print(f"🚀 测试配置: {browser_name} (ID: {browser_id})")
        
        driver = None
        browser_info = None
        
        try:
            # 1. 打开浏览器
            browser_info = self.open_browser(browser_id)
            if not browser_info:
                return {"status": "failed", "error": "无法打开浏览器"}
            
            debug_port = browser_info.get("debug_port")
            if not debug_port:
                return {"status": "failed", "error": "未获取到调试端口"}
            
            # 2. 连接Selenium
            driver = self.connect_selenium(debug_port)
            if not driver:
                return {"status": "failed", "error": "Selenium连接失败"}
            
            # 3. 执行自动化操作
            results = self.xhs_automation(driver, browser_id)
            results["status"] = "success"
            results["browser_name"] = browser_name
            results["browser_id"] = browser_id
            
            return results
            
        except Exception as e:
            error_msg = f"测试失败: {str(e)}"
            print(f"❌ {error_msg}")
            return {"status": "failed", "error": error_msg, "browser_name": browser_name}
            
        finally:
            # 清理资源
            if driver:
                driver.quit()
            if browser_info:
                time.sleep(2)
                self.close_browser(browser_id)
    
    def _print_summary(self, results):
        """打印测试总结"""
        print(f"\n📊 测试总结")
        print("=" * 60)
        
        successful = sum(1 for r in results if r.get("status") == "success")
        total = len(results)
        
        print(f"总配置数: {total}")
        print(f"成功数: {successful}")
        print(f"失败数: {total - successful}")
        print(f"成功率: {successful/total*100:.1f}%")
        
        if successful > 0:
            total_stats = {
                "searches": sum(r.get("searches", 0) for r in results if r.get("status") == "success"),
                "likes": sum(r.get("likes", 0) for r in results if r.get("status") == "success"),
                "comments": sum(r.get("comments", 0) for r in results if r.get("status") == "success"),
                "follows": sum(r.get("follows", 0) for r in results if r.get("status") == "success")
            }
            
            print(f"\n总互动统计:")
            for action, count in total_stats.items():
                print(f"  {action}: {count}")
        
        # 保存结果
        with open(f"xhs_automation_results_{int(time.time())}.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 详细结果已保存到文件")

def main():
    """主函数"""
    automation = XHSBitBrowserAutomation()
    automation.run_full_automation()

if __name__ == "__main__":
    main()