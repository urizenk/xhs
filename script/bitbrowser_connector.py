#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器连接器 - 使用诊断工具找到的配置
"""

import json
import os
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

class BitBrowserConnector:
    """比特指纹浏览器连接器"""
    
    def __init__(self):
        self.api_config = self.load_api_config()
        if not self.api_config:
            raise Exception("未找到可用的API配置，请先运行 bitbrowser_debug.py")
    
    def load_api_config(self):
        """加载API配置"""
        config_file = "bitbrowser_api_config.json"
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        return None
    
    def create_profile(self, profile_name):
        """创建浏览器配置文件"""
        api_url = self.api_config["api_url"]
        
        # 构建创建配置的API调用
        create_data = {
            "name": profile_name,
            "domain_name": "www.xiaohongshu.com",
            "open_urls": ["https://www.xiaohongshu.com"],
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "resolution": "1920x1080"
        }
        
        try:
            # 尝试不同的创建端点
            create_endpoints = ["/browser/create", "/api/browser/create", "/create"]
            
            for endpoint in create_endpoints:
                if endpoint.replace("/", "") in str(self.api_config.get("working_endpoints", [])):
                    response = requests.post(f"{api_url}{endpoint}", json=create_data)
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ 配置文件创建成功: {profile_name}")
                        return result.get("data", {}).get("id")
            
            print(f"❌ 配置文件创建失败")
            return None
            
        except Exception as e:
            print(f"❌ 创建配置文件异常: {str(e)}")
            return None
    
    def open_browser(self, profile_id):
        """打开浏览器"""
        api_url = self.api_config["api_url"]
        
        try:
            # 尝试不同的打开端点
            open_endpoints = ["/browser/open", "/api/browser/open", "/open"]
            
            for endpoint in open_endpoints:
                params = {"id": profile_id}
                response = requests.get(f"{api_url}{endpoint}", params=params)
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        browser_info = result.get("data", {})
                        print(f"✅ 浏览器打开成功: {profile_id}")
                        return browser_info
            
            print(f"❌ 浏览器打开失败")
            return None
            
        except Exception as e:
            print(f"❌ 打开浏览器异常: {str(e)}")
            return None
    
    def close_browser(self, profile_id):
        """关闭浏览器"""
        api_url = self.api_config["api_url"]
        
        try:
            close_endpoints = ["/browser/close", "/api/browser/close", "/close"]
            
            for endpoint in close_endpoints:
                params = {"id": profile_id}
                response = requests.get(f"{api_url}{endpoint}", params=params)
                
                if response.status_code == 200:
                    print(f"✅ 浏览器关闭成功: {profile_id}")
                    return True
            
            print(f"❌ 浏览器关闭失败")
            return False
            
        except Exception as e:
            print(f"❌ 关闭浏览器异常: {str(e)}")
            return False
    
    def connect_to_browser(self, browser_info):
        """连接到已打开的浏览器"""
        try:
            debug_port = browser_info.get("debug_port")
            if not debug_port:
                raise Exception("未获取到调试端口")
            
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            
            driver = webdriver.Chrome(options=options)
            print(f"✅ Selenium连接成功，调试端口: {debug_port}")
            return driver
            
        except Exception as e:
            print(f"❌ Selenium连接失败: {str(e)}")
            return None
    
    def test_full_workflow(self):
        """测试完整工作流程"""
        print("🧪 测试比特指纹浏览器完整工作流程...")
        
        profile_name = "XHS_Test_Profile"
        
        try:
            # 1. 创建配置文件
            profile_id = self.create_profile(profile_name)
            if not profile_id:
                return False
            
            # 2. 打开浏览器
            browser_info = self.open_browser(profile_id)
            if not browser_info:
                return False
            
            # 3. 连接Selenium
            driver = self.connect_to_browser(browser_info)
            if not driver:
                return False
            
            # 4. 测试导航
            print("🌐 测试导航到小红书...")
            driver.get("https://www.xiaohongshu.com")
            
            import time
            time.sleep(5)
            
            if "小红书" in driver.title:
                print("✅ 小红书页面加载成功")
            else:
                print("❌ 小红书页面加载失败")
            
            # 5. 清理
            input("按回车关闭浏览器...")
            driver.quit()
            self.close_browser(profile_id)
            
            print("🎉 完整工作流程测试成功！")
            return True
            
        except Exception as e:
            print(f"❌ 工作流程测试失败: {str(e)}")
            return False

def main():
    """主函数"""
    try:
        connector = BitBrowserConnector()
        connector.test_full_workflow()
    except Exception as e:
        print(f"❌ 连接器初始化失败: {str(e)}")
        print("💡 请先运行: python bitbrowser_debug.py")

if __name__ == "__main__":
    main()