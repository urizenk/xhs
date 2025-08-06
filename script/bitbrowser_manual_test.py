#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器手动配置测试方案
通过手动启动比特指纹浏览器窗口，然后用Selenium连接调试端口
"""

import time
import random
import json
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

class BitBrowserXHSAutomator:
    """比特指纹浏览器小红书自动化测试器"""
    
    def __init__(self):
        self.base_url = "https://www.xiaohongshu.com"
        
        # 测试关键词
        self.test_keywords = [
            "美妆推荐", "护肤心得", "穿搭分享", "生活好物", "减肥日记"
        ]
        
        # 评论内容
        self.comments = {
            "美妆": [
                "这个色号好好看！求链接🔗",
                "姐妹这个牌子怎么样？适合干皮吗？",
                "看起来效果不错，收藏了！💕",
                "请问这个遮瑕效果怎么样？",
                "博主皮肤状态好好，羡慕💅"
            ],
            "穿搭": [
                "这套搭配好有feel，在哪买的？",
                "博主身材比例太好了吧！",
                "这个色彩搭配绝了👗",
                "求同款链接！看上了那件外套",
                "这样搭配显高又显瘦！"
            ],
            "生活": [
                "生活太有仪式感了！✨",
                "这个推荐很实用，谢谢分享",
                "看起来就很有生活品质感",
                "求购买链接！种草了🌱",
                "太有用了，收藏起来慢慢看"
            ],
            "通用": [
                "内容很不错，学到了！",
                "感谢博主的详细分享",
                "这个教程太实用了",
                "博主好会，关注了！",
                "收藏了，有空试试这个方法"
            ]
        }
        
        # 艾特用户
        self.at_users = [
            "@小红薯好物推荐",
            "@种草小分队", 
            "@好物分享官",
            "@美妆达人"
        ]
    
    def connect_to_bitbrowser(self, debug_port):
        """连接到比特指纹浏览器的调试端口"""
        try:
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            driver = webdriver.Chrome(options=options)
            logger.info(f"✅ 成功连接到比特指纹浏览器，调试端口: {debug_port}")
            return driver
            
        except Exception as e:
            logger.error(f"❌ 连接比特指纹浏览器失败: {str(e)}")
            return None
    
    def test_single_account(self, account_name, debug_port, test_keywords=None):
        """测试单个账号"""
        test_keywords = test_keywords or self.test_keywords[:2]
        
        print(f"\n🚀 开始测试账号: {account_name} (端口: {debug_port})")
        print("=" * 60)
        
        driver = None
        results = {
            "account": account_name,
            "debug_port": debug_port,
            "status": "started",
            "interactions": {
                "searches": 0,
                "likes": 0,
                "comments": 0,
                "follows": 0,
                "keyword_matches": 0
            },
            "errors": []
        }
        
        try:
            # 1. 连接到比特指纹浏览器
            driver = self.connect_to_bitbrowser(debug_port)
            if not driver:
                raise Exception("无法连接到比特指纹浏览器")
            
            # 2. 导航到小红书
            print("📱 导航到小红书...")
            driver.get(self.base_url)
            time.sleep(3)
            
            # 3. 检查登录状态
            if self._check_login_needed(driver):
                print("⚠️  需要登录，请在浏览器中完成登录")
                input("完成登录后按回车继续...")
            
            # 4. 测试推荐页互动
            print("🎯 测试推荐页互动...")
            recommend_result = self._test_recommend_page(driver)
            results["interactions"]["likes"] += recommend_result.get("likes", 0)
            results["interactions"]["comments"] += recommend_result.get("comments", 0)
            results["interactions"]["follows"] += recommend_result.get("follows", 0)
            
            # 5. 测试关键词搜索
            for keyword in test_keywords:
                print(f"🔍 测试关键词: {keyword}")
                search_result = self._test_keyword_search(driver, keyword)
                results["interactions"]["searches"] += 1
                results["interactions"]["likes"] += search_result.get("likes", 0)
                results["interactions"]["comments"] += search_result.get("comments", 0)
                results["interactions"]["follows"] += search_result.get("follows", 0)
                results["interactions"]["keyword_matches"] += search_result.get("keyword_matches", 0)
                
                # 关键词间延迟
                time.sleep(random.uniform(20, 40))
            
            results["status"] = "completed"
            print(f"✅ 账号 {account_name} 测试完成")
            
        except Exception as e:
            error_msg = f"账号 {account_name} 测试失败: {str(e)}"
            logger.error(error_msg)
            results["errors"].append(error_msg)
            results["status"] = "failed"
            
        finally:
            if driver:
                print("💡 保持浏览器窗口打开以便查看结果...")
                input("按回车关闭浏览器...")
                driver.quit()
        
        return results
    
    def _check_login_needed(self, driver):
        """检查是否需要登录"""
        try:
            # 查找登录按钮
            login_buttons = driver.find_elements(By.XPATH, '//button[contains(text(), "登录")] | //a[contains(text(), "登录")]')
            return len(login_buttons) > 0
        except:
            return False
    
    def _test_recommend_page(self, driver):
        """测试推荐页互动"""
        result = {"likes": 0, "comments": 0, "follows": 0}
        
        try:
            # 确保在推荐页
            try:
                recommend_btn = driver.find_element(By.XPATH, '//div[contains(text(), "推荐") or contains(text(), "发现")]')
                recommend_btn.click()
                time.sleep(2)
            except:
                pass  # 可能已经在推荐页
            
            # 滚动加载内容
            self._scroll_page(driver, 3)
            
            # 获取笔记
            notes = self._get_note_elements(driver)
            if not notes:
                print("⚠️  推荐页未找到笔记")
                return result
            
            # 随机选择2-3个笔记进行互动
            selected_notes = random.sample(notes, min(3, len(notes)))
            
            for note in selected_notes:
                try:
                    if self._note_contains_keywords(note):
                        interactions = self._interact_with_note(driver, note, "推荐页")
                        result["likes"] += interactions.get("liked", 0)
                        result["comments"] += interactions.get("commented", 0)
                        result["follows"] += interactions.get("followed", 0)
                    
                    time.sleep(random.uniform(5, 10))
                    
                except Exception as e:
                    print(f"⚠️  推荐页笔记互动失败: {str(e)}")
            
            print(f"📊 推荐页互动结果: {result}")
            
        except Exception as e:
            print(f"❌ 推荐页测试失败: {str(e)}")
        
        return result
    
    def _test_keyword_search(self, driver, keyword):
        """测试关键词搜索"""
        result = {"likes": 0, "comments": 0, "follows": 0, "keyword_matches": 0}
        
        try:
            # 执行搜索
            if not self._search_keyword(driver, keyword):
                print(f"❌ 关键词搜索失败: {keyword}")
                return result
            
            time.sleep(3)
            
            # 获取搜索结果
            notes = self._get_note_elements(driver)
            if not notes:
                print(f"⚠️  关键词 {keyword} 无搜索结果")
                return result
            
            # 查找包含关键词的笔记
            target_notes = []
            for note in notes[:10]:
                if self._note_contains_target_keyword(note, keyword):
                    target_notes.append(note)
                    result["keyword_matches"] += 1
            
            print(f"🎯 找到 {len(target_notes)} 个包含关键词的笔记")
            
            # 对目标笔记进行互动
            selected_notes = target_notes[:2] if target_notes else notes[:2]
            
            for note in selected_notes:
                try:
                    interactions = self._interact_with_note(driver, note, f"搜索-{keyword}")
                    result["likes"] += interactions.get("liked", 0)
                    result["comments"] += interactions.get("commented", 0)
                    result["follows"] += interactions.get("followed", 0)
                    
                    time.sleep(random.uniform(8, 15))
                    
                except Exception as e:
                    print(f"⚠️  搜索笔记互动失败: {str(e)}")
            
            print(f"📊 关键词 {keyword} 互动结果: {result}")
            
        except Exception as e:
            print(f"❌ 关键词搜索测试失败: {str(e)}")
        
        return result
    
    def _search_keyword(self, driver, keyword):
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
                print("❌ 未找到搜索框")
                return False
            
            # 清空并输入关键词
            search_box.clear()
            time.sleep(0.5)
            self._human_type(search_box, keyword)
            search_box.send_keys(Keys.ENTER)
            
            print(f"✅ 搜索关键词: {keyword}")
            return True
            
        except Exception as e:
            print(f"❌ 搜索失败: {str(e)}")
            return False
    
    def _get_note_elements(self, driver):
        """获取笔记元素"""
        try:
            note_selectors = [
                '//div[contains(@class, "note-item")]',
                '//a[contains(@class, "cover")]',
                '//div[contains(@class, "feeds-item")]',
                '//section[contains(@class, "note")]'
            ]
            
            for selector in note_selectors:
                try:
                    notes = driver.find_elements(By.XPATH, selector)
                    if notes and len(notes) > 0:
                        print(f"📝 找到 {len(notes)} 个笔记")
                        return notes
                except:
                    continue
            
            print("⚠️  未找到笔记元素")
            return []
            
        except Exception as e:
            print(f"❌ 获取笔记失败: {str(e)}")
            return []
    
    def _note_contains_keywords(self, note_element):
        """检查笔记是否包含基础关键词"""
        try:
            note_text = note_element.text.lower()
            basic_keywords = ['推荐', '好用', '种草', '分享', '测评', '好物']
            return any(keyword in note_text for keyword in basic_keywords)
        except:
            return False
    
    def _note_contains_target_keyword(self, note_element, target_keyword):
        """检查笔记是否包含目标关键词"""
        try:
            note_text = note_element.text.lower()
            return target_keyword.lower() in note_text
        except:
            return False
    
    def _interact_with_note(self, driver, note_element, source):
        """与笔记进行互动"""
        result = {"liked": 0, "commented": 0, "followed": 0}
        
        try:
            # 获取笔记链接
            note_link = note_element.find_element(By.TAG_NAME, 'a')
            note_url = note_link.get_attribute('href')
            
            # 在新窗口打开
            original_window = driver.current_window_handle
            driver.execute_script(f"window.open('{note_url}');")
            driver.switch_to.window(driver.window_handles[-1])
            
            time.sleep(random.uniform(3, 6))
            
            # 执行互动
            if random.choice([True, False]):  # 50% 概率点赞
                if self._like_note(driver):
                    result["liked"] = 1
                    print(f"👍 点赞成功 ({source})")
            
            if random.choice([True, False, False]):  # 33% 概率评论
                if self._comment_note(driver, source):
                    result["commented"] = 1
                    print(f"💬 评论成功 ({source})")
            
            if random.choice([True, False, False, False]):  # 25% 概率关注
                if self._follow_author(driver):
                    result["followed"] = 1
                    print(f"👥 关注成功 ({source})")
            
            # 检查评论区互动
            self._interact_with_comments(driver)
            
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
                    return True
                except:
                    continue
            return False
        except:
            return False
    
    def _comment_note(self, driver, source):
        """评论笔记"""
        try:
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
            comment_text = self._get_comment_text(source)
            
            # 输入评论
            comment_box.click()
            time.sleep(1)
            self._human_type(comment_box, comment_text)
            
            # 这里不实际发布，只是测试输入
            print(f"💭 评论内容: {comment_text}")
            time.sleep(2)
            comment_box.clear()  # 清空以避免实际发布
            
            return True
            
        except Exception as e:
            return False
    
    def _follow_author(self, driver):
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
                    # 这里不实际点击关注，只是测试找到按钮
                    print("👥 找到关注按钮（测试模式，未实际关注）")
                    time.sleep(1)
                    return True
                except:
                    continue
            return False
        except:
            return False
    
    def _interact_with_comments(self, driver):
        """与评论区互动"""
        try:
            # 滚动到评论区
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            # 查找评论
            comments = driver.find_elements(By.XPATH, '//div[contains(@class, "comment")]')
            
            for comment in comments[:3]:  # 最多处理3条评论
                try:
                    comment_text = comment.text.lower()
                    # 检查是否包含关键词
                    if any(keyword in comment_text for keyword in ['推荐', '好用', '链接', '哪里买']):
                        # 找到点赞按钮
                        like_btn = comment.find_element(By.XPATH, './/span[contains(@class, "like")]')
                        if like_btn:
                            like_btn.click()
                            print("👍 评论点赞成功")
                            time.sleep(1)
                            break
                except:
                    continue
                    
        except Exception as e:
            pass
    
    def _get_comment_text(self, source):
        """获取评论文本"""
        try:
            # 根据来源选择评论
            if "美妆" in source:
                comments = self.comments["美妆"]
            elif "穿搭" in source:
                comments = self.comments["穿搭"]
            elif "生活" in source:
                comments = self.comments["生活"]
            else:
                comments = self.comments["通用"]
            
            comment = random.choice(comments)
            
            # 25% 概率添加艾特
            if random.choice([True, False, False, False]):
                at_user = random.choice(self.at_users)
                comment = f"{comment} {at_user}"
            
            return comment
            
        except:
            return "内容很不错，学到了！"
    
    def _human_type(self, element, text):
        """模拟人类输入"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
    
    def _scroll_page(self, driver, scrolls=3):
        """滚动页面"""
        for i in range(scrolls):
            driver.execute_script("window.scrollBy(0, window.innerHeight);")
            time.sleep(random.uniform(1, 3))

def main():
    """主函数"""
    automator = BitBrowserXHSAutomator()
    
    print("🤖 比特指纹浏览器 + 小红书自动化测试")
    print("=" * 60)
    print("📋 操作说明:")
    print("1. 在比特指纹浏览器中手动创建5个配置文件")
    print("2. 逐个启动配置文件（会自动打开Chrome窗口）")
    print("3. 记录每个窗口的调试端口号")
    print("4. 运行此脚本进行自动化测试")
    print("=" * 60)
    
    # 配置测试账号和端口
    test_accounts = [
        {"name": "测试账号1", "port": 9222},
        {"name": "测试账号2", "port": 9223},
        {"name": "测试账号3", "port": 9224}, 
        {"name": "测试账号4", "port": 9225},
        {"name": "测试账号5", "port": 9226}
    ]
    
    print("🔧 默认调试端口配置:")
    for account in test_accounts:
        print(f"  {account['name']}: {account['port']}")
    
    print("\n💡 如果端口不对，请手动修改代码中的端口号")
    
    choice = input("\n选择测试模式:\n1. 测试单个账号\n2. 测试所有账号\n请输入选择 (1/2): ").strip()
    
    if choice == "1":
        # 单账号测试
        print("\n可用账号:")
        for i, account in enumerate(test_accounts):
            print(f"  {i}: {account['name']} (端口: {account['port']})")
        
        try:
            index = int(input("选择账号索引: "))
            if 0 <= index < len(test_accounts):
                account = test_accounts[index]
                
                # 自定义端口
                port_input = input(f"调试端口 (默认{account['port']}): ").strip()
                if port_input:
                    account['port'] = int(port_input)
                
                # 开始测试
                result = automator.test_single_account(account['name'], account['port'])
                
                print(f"\n📊 测试结果:")
                print(f"账号: {result['account']}")
                print(f"状态: {result['status']}")
                print(f"互动统计: {result['interactions']}")
                if result['errors']:
                    print(f"错误: {result['errors']}")
            else:
                print("❌ 无效的账号索引")
        except ValueError:
            print("❌ 请输入有效数字")
    
    elif choice == "2":
        # 所有账号测试
        print("\n🚀 开始测试所有账号...")
        input("确保所有比特指纹浏览器窗口已启动，按回车继续...")
        
        all_results = []
        for account in test_accounts:
            print(f"\n{'='*60}")
            result = automator.test_single_account(account['name'], account['port'])
            all_results.append(result)
            
            if account != test_accounts[-1]:  # 不是最后一个
                delay = 30
                print(f"⏰ 等待 {delay} 秒后测试下一个账号...")
                time.sleep(delay)
        
        # 输出总结
        print(f"\n📊 所有账号测试完成!")
        print("=" * 60)
        
        successful = sum(1 for r in all_results if r['status'] == 'completed')
        total = len(all_results)
        
        print(f"总账号数: {total}")
        print(f"成功数: {successful}")
        print(f"成功率: {successful/total*100:.1f}%")
        
        total_interactions = {
            'searches': sum(r['interactions']['searches'] for r in all_results),
            'likes': sum(r['interactions']['likes'] for r in all_results),
            'comments': sum(r['interactions']['comments'] for r in all_results),
            'follows': sum(r['interactions']['follows'] for r in all_results),
            'keyword_matches': sum(r['interactions']['keyword_matches'] for r in all_results)
        }
        
        print(f"\n总互动统计:")
        for action, count in total_interactions.items():
            print(f"  {action}: {count}")
        
        # 保存结果
        with open(f"bitbrowser_test_results_{int(time.time())}.json", "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 详细结果已保存到文件")
    
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()