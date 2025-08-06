import os
import time
import random
import logging
import json
import threading
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (NoSuchElementException, 
                                      TimeoutException,
                                      WebDriverException)
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('xhs_automation.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ProxyManager:
    def __init__(self):
        self.proxies = self._load_proxies()
        self.current_index = 0
        self.bad_proxies = set()
        
    def _load_proxies(self):
        """加载代理列表"""
        try:
            with open('config/proxies.txt', 'r') as f:
                return [line.strip() for line in f if line.strip()]
        except Exception as e:
            logger.error("Failed to load proxies: %s", str(e))
            return []
    
    def get_next_proxy(self):
        """获取下一个可用代理"""
        if not self.proxies:
            return None
            
        while True:
            if self.current_index >= len(self.proxies):
                self.current_index = 0
                
            proxy = self.proxies[self.current_index]
            self.current_index += 1
            
            if proxy not in self.bad_proxies:
                return proxy
                
            if len(self.bad_proxies) >= len(self.proxies):
                logger.error("All proxies marked as bad!")
                return None
    
    def mark_bad_proxy(self, proxy):
        """标记失效代理"""
        self.bad_proxies.add(proxy)
        logger.warning("Proxy marked as bad: %s", proxy)

class AccountManager:
    def __init__(self):
        self.accounts = self._load_accounts()
        self.lock = threading.Lock()
        
    def _load_accounts(self):
        """加载账号列表"""
        try:
            with open('config/accounts.json', 'r') as f:
                accounts = json.load(f)
                return {acc['profile_id']: acc for acc in accounts}
        except Exception as e:
            logger.error("Failed to load accounts: %s", str(e))
            return {}
    
    def get_available_account(self):
        """获取可用账号"""
        with self.lock:
            for profile_id, acc in self.accounts.items():
                if acc['status'] == 'active' and \
                   (time.time() - acc.get('last_used', 0)) > acc.get('cooldown', 3600):
                    acc['last_used'] = time.time()
                    return profile_id
                    
        logger.warning("No available accounts at the moment")
        return None
    
    def mark_account_banned(self, profile_id):
        """标记账号被封"""
        with self.lock:
            if profile_id in self.accounts:
                self.accounts[profile_id]['status'] = 'banned'
                logger.critical("Account %s marked as banned", profile_id)
    
    def save_accounts(self):
        """保存账号状态"""
        with self.lock:
            try:
                with open('config/accounts.json', 'w') as f:
                    json.dump(list(self.accounts.values()), f, indent=2)
            except Exception as e:
                logger.error("Failed to save accounts: %s", str(e))

class StatusMonitor:
    def __init__(self):
        self.status_data = {}
        self.start_time = time.time()
        
    def update(self, profile_id, status, **kwargs):
        """更新状态"""
        self.status_data[profile_id] = {
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'details': kwargs
        }
        self._save_status()
    
    def _save_status(self):
        """保存状态到文件"""
        try:
            with open('status/current_status.json', 'w') as f:
                json.dump({
                    'overview': self.get_summary(),
                    'details': self.status_data
                }, f, indent=2)
        except Exception as e:
            logger.error("Failed to save status: %s", str(e))
    
    def get_summary(self):
        """获取运行摘要"""
        success = sum(1 for v in self.status_data.values() if v['status'] == 'completed')
        failed = sum(1 for v in self.status_data.values() if v['status'] == 'failed')
        
        return {
            'running_time': time.time() - self.start_time,
            'total_tasks': len(self.status_data),
            'success': success,
            'failed': failed,
            'success_rate': success / len(self.status_data) if self.status_data else 0
        }
    
    def print_real_time_status(self):
        """打印实时状态"""
        summary = self.get_summary()
        print("\n=== 实时状态监控 ===")
        print(f"运行时间: {summary['running_time']/60:.1f} 分钟")
        print(f"完成任务: {summary['success']}/{summary['total_tasks']}")
        print(f"成功率: {summary['success_rate']*100:.1f}%")
        
        # 打印最近5个任务
        print("\n最近任务:")
        recent = sorted(self.status_data.items(), 
                       key=lambda x: x[1]['timestamp'], 
                       reverse=True)[:5]
        for profile, data in recent:
            print(f"{profile}: {data['status']} - {data.get('details',{}).get('keyword','')}")

class XHSBrowserController:
    def __init__(self):
        self.browser_path = os.getenv("BIT_BROWSER_PATH", r"C:\Program Files\BitBrowser\bitbrowser.exe")
        self.profile_dir = os.getenv("PROFILE_DIR", r"C:\Users\YourName\BitBrowser\Profile")
        self.proxy_manager = ProxyManager()
        self.operation_records = {}
        
        # 加载配置
        self._load_config()
        
        logger.info("Browser controller initialized with %d profiles", len(self.profile_configs))
    
    def _load_config(self):
        """加载配置文件"""
        try:
            with open('config/profiles.json') as f:
                self.profile_configs = json.load(f)
            with open('config/actions.json') as f:
                self.action_configs = json.load(f)
        except Exception as e:
            logger.error("Failed to load config files: %s", str(e))
            raise
        
    def create_driver(self, profile_id, proxy=None):
        """创建浏览器实例"""
        try:
            options = webdriver.ChromeOptions()
            options.binary_location = self.browser_path
            options.add_argument(f"--user-data-dir={self.profile_dir}/{profile_id}")
            
            # 代理设置
            if proxy:
                options.add_argument(f"--proxy-server={proxy}")
            
            # 反检测设置
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            
            driver = webdriver.Chrome(options=options)
            
            # 注入反检测脚本
            self._inject_stealth_js(driver)
            
            logger.info("Browser instance created for profile %s with proxy %s", 
                      profile_id, proxy if proxy else "None")
            return driver
            
        except Exception as e:
            logger.error("Failed to create driver for profile %s: %s", profile_id, str(e))
            raise
    
    def _inject_stealth_js(self, driver):
        """注入反检测JS脚本"""
        try:
            with open('js/stealth.min.js', 'r') as f:
                js = f.read()
            driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
                "source": js
            })
        except Exception as e:
            logger.warning("Failed to inject stealth JS: %s", str(e))

class XHSAutomator:
    def __init__(self, browser_controller):
        self.controller = browser_controller
        self.base_url = "https://www.xiaohongshu.com"
        self.status_monitor = StatusMonitor()
        
        logger.info("XHS Automator initialized")
    
    def run_account_task(self, profile_id, keyword):
        """执行单个账号任务"""
        driver = None
        proxy = self.controller.proxy_manager.get_next_proxy()
        account_status = "started"
        
        try:
            # 初始化浏览器
            driver = self.controller.create_driver(profile_id, proxy)
            self._login(driver, profile_id)
            
            # 执行搜索和互动
            search_success = self._search_keyword(driver, keyword)
            if not search_success:
                raise Exception("Search operation failed")
                
            notes = self._get_notes(driver)
            if not notes:
                logger.warning("No notes found for keyword: %s", keyword)
                return
                
            for note in notes[:3]:  # 只处理前3条笔记
                self._process_note(driver, note, profile_id)
                
            account_status = "completed"
            
        except Exception as e:
            account_status = "failed"
            logger.error("Account task failed for %s: %s", profile_id, str(e), exc_info=True)
            
            # 检查是否被封禁
            if self._check_account_banned(driver):
                logger.critical("Account %s might be banned!", profile_id)
                self.controller.mark_account_banned(profile_id)
            
        finally:
            if driver:
                driver.quit()
                
            # 更新状态监控
            self.status_monitor.update(
                profile_id=profile_id,
                status=account_status,
                keyword=keyword,
                proxy=proxy
            )
            
            # 随机休息
            self._random_delay(30, 120)
    
    def _login(self, driver, profile_id):
        """处理登录状态"""
        try:
            driver.get(f"{self.base_url}/explore")
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, '//*[contains(text(),"发现")]'))
            )
            logger.info("Login check passed for %s", profile_id)
            return True
            
        except TimeoutException:
            logger.warning("Login might be required for %s", profile_id)
            try:
                # 尝试自动处理登录
                login_btn = driver.find_element(By.XPATH, '//button[contains(text(),"登录")]')
                login_btn.click()
                
                # 等待用户手动登录
                WebDriverWait(driver, 120).until(
                    EC.presence_of_element_located((By.XPATH, '//*[contains(text(),"发现")]'))
                )
                logger.info("Manual login completed for %s", profile_id)
                return True
                
            except Exception as e:
                logger.error("Login failed for %s: %s", profile_id, str(e))
                raise Exception("Login failed")
    
    def _search_keyword(self, driver, keyword):
        """执行关键词搜索"""
        try:
            logger.debug("Searching for keyword: %s", keyword)
            
            # 随机延迟
            self._random_delay(2, 5)
            
            # 定位搜索框
            search_box = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, '//input[@placeholder="搜索"]'))
            )
            
            # 模拟人类输入
            self._human_type(search_box, keyword)
            
            # 提交搜索
            search_box.submit()
            
            # 等待结果加载
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, '//div[contains(@class,"note-item")]'))
            )
            
            logger.info("Search completed for keyword: %s", keyword)
            return True
            
        except Exception as e:
            logger.error("Search failed for keyword %s: %s", keyword, str(e))
            return False
    
    def _get_notes(self, driver):
        """获取笔记列表"""
        try:
            notes = driver.find_elements(By.XPATH, '//div[contains(@class,"note-item")]')
            logger.debug("Found %d notes", len(notes))
            return notes
        except Exception as e:
            logger.error("Failed to get notes: %s", str(e))
            return []
    
    def _process_note(self, driver, note, profile_id):
        """处理单条笔记"""
        try:
            # 打开笔记
            note_url = note.find_element(By.TAG_NAME, 'a').get_attribute('href')
            driver.execute_script(f"window.open('{note_url}');")
            driver.switch_to.window(driver.window_handles[-1])
            
            # 等待笔记加载
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, '//div[contains(@class,"detail-content")]'))
            )
            
            # 执行互动操作
            self._like_note(driver, profile_id)
            self._comment_note(driver, profile_id)
            self._follow_author(driver, profile_id)
            
            # 关闭标签页
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
            
            logger.info("Processed note: %s", note_url)
            
        except Exception as e:
            logger.error("Failed to process note: %s", str(e))
            if len(driver.window_handles) > 1:
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
    
    def _like_note(self, driver, profile_id):
        """点赞笔记"""
        try:
            self._random_delay(3, 8)
            
            like_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, '//span[contains(@class,"like-btn")]'))
            )
            like_btn.click()
            
            logger.debug("Liked note for %s", profile_id)
            
        except Exception as e:
            logger.warning("Failed to like note for %s: %s", profile_id, str(e))
    
    def _comment_note(self, driver, profile_id):
        """评论笔记"""
        try:
            self._random_delay(5, 12)
            
            # 获取随机评论内容
            comment = random.choice(self.controller.action_configs["comments"])
            
            comment_box = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//textarea[@placeholder="说点什么..."]'))
            )
            self._human_type(comment_box, comment)
            
            submit_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(text(),"发布")]'))
            )
            submit_btn.click()
            
            logger.debug("Commented on note for %s: %s", profile_id, comment)
            
        except Exception as e:
            logger.warning("Failed to comment for %s: %s", profile_id, str(e))
    
    def _follow_author(self, driver, profile_id):
        """关注作者"""
        try:
            self._random_delay(10, 20)
            
            follow_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(text(),"关注")]'))
            )
            follow_btn.click()
            
            logger.debug("Followed author for %s", profile_id)
            
        except Exception as e:
            logger.warning("Failed to follow author for %s: %s", profile_id, str(e))
    
    def _human_type(self, element, text):
        """模拟人类输入"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.1, 0.3))
    
    def _random_delay(self, min_sec, max_sec):
        """随机延迟"""
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)
    
    def _check_account_banned(self, driver):
        """检查账号是否被封禁"""
        try:
            if "验证码" in driver.page_source or "账号异常" in driver.page_source:
                return True
            return False
        except:
            return False

class XHSControlCenter:
    def __init__(self):
        self.browser_controller = XHSBrowserController()
        self.account_manager = AccountManager()
        self.proxy_manager = ProxyManager()
        self.automator = XHSAutomator(self.browser_controller)
        self.status_monitor = StatusMonitor()
        
        # 加载关键词
        self.keywords = self._load_keywords()
        
        logger.info("XHS Control Center initialized with %d keywords", len(self.keywords))
    
    def _load_keywords(self):
        """加载关键词列表"""
        try:
            with open('config/keywords.txt', 'r') as f:
                return [line.strip() for line in f if line.strip()]
        except Exception as e:
            logger.error("Failed to load keywords: %s", str(e))
            return ["美妆", "护肤", "穿搭"]  # 默认关键词
    
    def start_operation(self, max_workers=3):
        """启动群控操作"""
        logger.info("Starting operation with %d workers", max_workers)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            
            while True:
                try:
                    # 获取可用账号
                    profile_id = self.account_manager.get_available_account()
                    if not profile_id:
                        logger.warning("No available accounts, waiting...")
                        time.sleep(60)
                        continue
                    
                    # 随机选择关键词
                    keyword = random.choice(self.keywords)
                    
                    # 提交任务
                    future = executor.submit(
                        self.automator.run_account_task,
                        profile_id=profile_id,
                        keyword=keyword
                    )
                    futures.append(future)
                    
                    # 打印状态
                    if len(futures) % 5 == 0:
                        self.status_monitor.print_real_time_status()
                    
                    # 控制任务提交速度
                    time.sleep(random.uniform(10, 30))
                    
                except KeyboardInterrupt:
                    logger.info("Shutting down gracefully...")
                    break
                except Exception as e:
                    logger.error("Unexpected error in main loop: %s", str(e), exc_info=True)
                    time.sleep(60)
        
        # 等待所有任务完成
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                logger.error("Task failed: %s", str(e))
        
        logger.info("All tasks completed")
        self.account_manager.save_accounts()

if __name__ == "__main__":
    try:
        # 初始化控制中心
        control_center = XHSControlCenter()
        
        # 启动系统
        control_center.start_operation(max_workers=3)
        
    except Exception as e:
        logger.critical("System crashed: %s", str(e), exc_info=True)
    finally:
        logger.info("System shutdown completed")