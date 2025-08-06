#!/usr/bin/env python3
"""
简单的Cookie测试脚本
"""
import requests
import json
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

class SimpleCookieTest:
    def __init__(self):
        self.api_url = "http://127.0.0.1:54345"
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': '317f45bce167488a8eecf9c3e00d4d62',
            'Content-Type': 'application/json'
        })
        
        # 账号5的Cookie
        self.test_cookies = "a1=18ce70c9de8s8s7xlkp9u9o7c4u6pcp9x3m1uj8a850000151304; abRequestId=4ee27a65-82e9-5ce7-a53e-c2a26a4e23ed; access-token-creator.xiaohongshu.com=customer.creator.AT-c7b81a70bb5141b09b07651ce2bb55db-c46f57a7b3704cd282eabfaac7cd9476; acw_tc=0a611c3117360226159823063e5651a5ef0f1736cddd94e9fa4dd5e9be2040; customer-sso-sid=66bfe1b400000000010095c4; customerClientId=393275672281686; galaxy.creator.beaker.session.id=1736022615925011045382; galaxy_creator_session_id=1736022615925011045382; gid=yYWfKdKfKJDSyYWfKdKfq1hAf1CMC8SJJTqlKiyl4x3lKJ28KTIySJ888Jj88ySq; loadts=1736022614; sec_poison_id=f81ccf8b-cfc1-44d3-b5f8-01ad7bc1dba7; unread={%22ub%22:%2266bfe1b400000000010095c4%22%2C%22ue%22:%221736022657%22%2C%22uc%22:0}; webBuild=4.48.1; webId=a7b3c7a2abd7b0c7830db88b0da85b54; web_session=040069b441b0434fe9ed5d7824e964e8c8f5d9; websectiga=c82c9c4f6066a90ad4cf99c71c1e4e5825bd82dd7b8eb5b94e6b2ad91b0b4ca8; x-user-id-creator.xiaohongshu.com=66bfe1b400000000010095c4; xsecappid=xhs-pc-web"

    def open_browser(self):
        """打开浏览器"""
        try:
            data = {"id": "ab111f4980be476c856a0a6ffc65b267"}  # 账号5的ID
            response = self.session.post(f"{self.api_url}/browser/open", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browser_info = result.get("data", {})
                    return browser_info
        except Exception as e:
            print(f"❌ 打开浏览器失败: {e}")
        return None

    def connect_selenium(self, browser_info):
        """连接Selenium"""
        try:
            debug_port = browser_info.get("http", "").split(":")[-1]
            chrome_driver_path = browser_info.get("driver", "")
            
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            
            if chrome_driver_path and os.path.exists(chrome_driver_path):
                service = Service(chrome_driver_path)
                driver = webdriver.Chrome(service=service, options=options)
                print(f"✅ 连接成功，端口: {debug_port}")
                return driver
        except Exception as e:
            print(f"❌ 连接失败: {e}")
        return None

    def test_cookies(self, driver):
        """测试Cookie设置"""
        try:
            print("🍪 开始测试Cookie...")
            
            # 访问小红书首页
            driver.get("https://www.xiaohongshu.com")
            time.sleep(3)
            
            # 清除现有cookies
            driver.delete_all_cookies()
            
            # 设置cookies
            cookie_pairs = self.test_cookies.split('; ')
            for cookie_pair in cookie_pairs:
                if '=' in cookie_pair:
                    name, value = cookie_pair.split('=', 1)
                    try:
                        driver.add_cookie({
                            'name': name.strip(),
                            'value': value.strip(),
                            'domain': '.xiaohongshu.com'
                        })
                        print(f"✅ 设置Cookie: {name.strip()}")
                    except:
                        pass
            
            # 刷新页面
            print("🔄 刷新页面...")
            driver.refresh()
            time.sleep(5)
            
            # 检查页面内容
            print("🔍 检查页面内容...")
            print(f"当前URL: {driver.current_url}")
            
            # 检查是否有登录按钮
            if "登录" in driver.page_source:
                print("❌ 页面仍显示登录按钮")
            else:
                print("✅ 页面未显示登录按钮")
                
            # 尝试访问个人中心
            print("🔍 尝试访问个人中心...")
            driver.get("https://www.xiaohongshu.com/user/profile/me")
            time.sleep(5)
            
            print(f"个人中心URL: {driver.current_url}")
            if "login" in driver.current_url:
                print("❌ 跳转到了登录页面")
            else:
                print("✅ 成功访问个人中心")
                
            # 保持浏览器打开30秒供手动检查
            print("🔍 浏览器将保持打开30秒，请手动检查...")
            time.sleep(30)
            
        except Exception as e:
            print(f"❌ Cookie测试失败: {e}")

    def close_browser(self):
        """关闭浏览器"""
        try:
            data = {"id": "ab111f4980be476c856a0a6ffc65b267"}
            response = self.session.post(f"{self.api_url}/browser/close", json=data)
            if response.status_code == 200:
                print("✅ 浏览器已关闭")
        except:
            pass

def main():
    test = SimpleCookieTest()
    
    print("🚀 开始Cookie测试...")
    
    # 1. 打开浏览器
    browser_info = test.open_browser()
    if not browser_info:
        print("❌ 无法打开浏览器")
        return
    
    # 2. 连接Selenium
    driver = test.connect_selenium(browser_info)
    if not driver:
        print("❌ 无法连接Selenium")
        test.close_browser()
        return
    
    # 3. 测试Cookie
    test.test_cookies(driver)
    
    # 4. 关闭浏览器
    test.close_browser()

if __name__ == "__main__":
    main()