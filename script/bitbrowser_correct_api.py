#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器正确API调用
根据官方流程图实现
"""

import requests
import json
import time
from selenium import webdriver

class BitBrowserCorrectAPI:
    """比特指纹浏览器正确API实现"""
    
    def __init__(self, api_url="http://127.0.0.1:54345", api_token="317f45bce167488a8eecf9c3e00d4d62"):
        self.api_url = api_url
        self.session = requests.Session()
        
        # 设置API Token
        self.session.headers.update({
            'x-api-key': api_token,
            'Content-Type': 'application/json'
        })
    
    def browser_update(self):
        """更新浏览器 - /browser/update"""
        try:
            response = self.session.post(f"{self.api_url}/browser/update")
            print(f"更新浏览器: {response.status_code}")
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"更新浏览器失败: {str(e)}")
        return None
    
    def browser_delete(self, browser_id):
        """删除浏览器 - /browser/delete"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/delete", json=data)
            print(f"删除浏览器: {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            print(f"删除浏览器失败: {str(e)}")
        return False
    
    def group_add(self, group_name):
        """创建分组 - /group/add"""
        try:
            data = {"name": group_name}
            response = self.session.post(f"{self.api_url}/group/add", json=data)
            print(f"创建分组: {response.status_code}")
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"创建分组失败: {str(e)}")
        return None
    
    def group_edit(self, group_id, group_name):
        """编辑分组 - /group/edit"""
        try:
            data = {"id": group_id, "name": group_name}
            response = self.session.post(f"{self.api_url}/group/edit", json=data)
            print(f"编辑分组: {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            print(f"编辑分组失败: {str(e)}")
        return False
    
    def browser_open(self, browser_id):
        """打开浏览器 - /browser/open"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/open", json=data)
            print(f"打开浏览器 {browser_id}: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"浏览器打开成功: {json.dumps(result, indent=2, ensure_ascii=False)}")
                return result
            else:
                print(f"打开浏览器失败: {response.text}")
                
        except Exception as e:
            print(f"打开浏览器异常: {str(e)}")
        return None
    
    def browser_close(self, browser_id):
        """关闭浏览器 - /browser/close"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/close", json=data)
            print(f"关闭浏览器 {browser_id}: {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            print(f"关闭浏览器失败: {str(e)}")
        return False
    
    def test_all_apis(self):
        """测试所有API端点"""
        print("🧪 测试比特指纹浏览器所有API端点")
        print("=" * 60)
        
        # 1. 测试更新浏览器
        print("1️⃣ 测试更新浏览器...")
        self.browser_update()
        
        # 2. 测试创建分组
        print("\n2️⃣ 测试创建分组...")
        group_result = self.group_add("XHS测试分组")
        
        # 3. 测试打开浏览器（使用假ID测试）
        print("\n3️⃣ 测试打开浏览器...")
        browser_result = self.browser_open("test_browser_id")
        
        # 4. 测试关闭浏览器
        print("\n4️⃣ 测试关闭浏览器...")
        self.browser_close("test_browser_id")
        
        return browser_result

def create_simple_xhs_test():
    """创建简单的小红书测试"""
    print("🤖 简单小红书自动化测试")
    print("=" * 40)
    
    # 1. 测试API连接
    api = BitBrowserCorrectAPI()
    api_result = api.test_all_apis()
    
    if not api_result:
        print("❌ API连接失败，请检查比特指纹浏览器是否运行")
        return False
    
    # 2. 手动模式说明
    print("\n📋 手动操作说明:")
    print("1. 在比特指纹浏览器中手动创建配置文件")
    print("2. 点击启动按钮打开浏览器窗口")
    print("3. 登录小红书账号")
    print("4. 运行下面的命令进行自动化测试")
    
    print("\n🚀 自动化测试命令:")
    print("python bitbrowser_manual_test.py")
    
    return True

def main():
    """主函数"""
    print("🔧 比特指纹浏览器API测试工具")
    print("=" * 50)
    
    choice = input("选择操作:\n1. 测试API连接\n2. 查看操作说明\n请输入 (1/2): ").strip()
    
    if choice == "1":
        api = BitBrowserCorrectAPI()
        api.test_all_apis()
    elif choice == "2":
        create_simple_xhs_test()
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()