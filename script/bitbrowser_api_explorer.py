#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器API探测器
深度探测API结构和可用端点
"""

import requests
import json
import time

class BitBrowserAPIExplorer:
    """比特指纹浏览器API探测器"""
    
    def __init__(self, api_url="http://127.0.0.1:54345"):
        self.api_url = api_url
        self.session = requests.Session()
    
    def test_root_endpoints(self):
        """测试根级端点"""
        print(f"🔍 探测根级端点: {self.api_url}")
        
        root_paths = [
            "",
            "/",
            "/api",
            "/v1",
            "/v2", 
            "/browser",
            "/automation",
            "/rpc",
            "/ws",
            "/websocket"
        ]
        
        for path in root_paths:
            try:
                url = f"{self.api_url}{path}"
                response = self.session.get(url, timeout=5)
                
                print(f"  {url}")
                print(f"    状态码: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"    ✅ 成功访问")
                    print(f"    Content-Type: {response.headers.get('content-type', 'unknown')}")
                    
                    # 尝试解析JSON
                    try:
                        data = response.json()
                        print(f"    JSON数据: {json.dumps(data, indent=2, ensure_ascii=False)[:300]}...")
                    except:
                        text = response.text[:200]
                        print(f"    文本内容: {text}...")
                        
                elif response.status_code == 405:
                    print(f"    ⚠️  方法不允许 (可能需要POST)")
                elif response.status_code == 401:
                    print(f"    🔑 需要认证")
                elif response.status_code == 403:
                    print(f"    🚫 禁止访问")
                else:
                    print(f"    ❌ 状态码: {response.status_code}")
                
                time.sleep(0.3)
                
            except Exception as e:
                print(f"    ❌ 异常: {str(e)}")
    
    def test_post_methods(self):
        """测试POST方法"""
        print(f"\n🔍 测试POST方法...")
        
        post_endpoints = [
            "/browser/list",
            "/api/browser/list",
            "/browser/create",
            "/api/browser/create",
            "/automation/list",
            "/rpc",
            "/api"
        ]
        
        for endpoint in post_endpoints:
            try:
                url = f"{self.api_url}{endpoint}"
                
                # 测试空POST
                response = self.session.post(url, timeout=5)
                print(f"  POST {url}: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        print(f"    ✅ POST成功: {json.dumps(data, ensure_ascii=False)[:200]}...")
                    except:
                        print(f"    ✅ POST成功: {response.text[:100]}...")
                
                # 测试JSON POST
                test_data = {"action": "list", "method": "browser.list"}
                response = self.session.post(url, json=test_data, timeout=5)
                if response.status_code != 404:
                    print(f"    JSON POST {url}: {response.status_code}")
                
                time.sleep(0.3)
                
            except Exception as e:
                print(f"    ❌ {endpoint}: {str(e)}")
    
    def test_websocket_info(self):
        """测试WebSocket相关信息"""
        print(f"\n🔍 测试WebSocket连接...")
        
        try:
            # 检查是否有WebSocket升级支持
            headers = {
                'Connection': 'Upgrade',
                'Upgrade': 'websocket',
                'Sec-WebSocket-Version': '13',
                'Sec-WebSocket-Key': 'test'
            }
            
            response = self.session.get(self.api_url, headers=headers, timeout=5)
            print(f"WebSocket测试: {response.status_code}")
            if response.status_code == 101:
                print("✅ 支持WebSocket升级")
            
        except Exception as e:
            print(f"❌ WebSocket测试失败: {str(e)}")
    
    def test_selenium_endpoints(self):
        """测试Selenium相关端点"""
        print(f"\n🔍 测试Selenium相关端点...")
        
        selenium_paths = [
            "/selenium",
            "/selenium/list", 
            "/selenium/status",
            "/wd/hub",
            "/wd/hub/status",
            "/grid/api/hub/status",
            "/status"
        ]
        
        for path in selenium_paths:
            try:
                url = f"{self.api_url}{path}"
                response = self.session.get(url, timeout=5)
                
                if response.status_code != 404:
                    print(f"  {url}: {response.status_code}")
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            print(f"    ✅ 数据: {json.dumps(data, ensure_ascii=False)[:200]}...")
                        except:
                            print(f"    ✅ 内容: {response.text[:100]}...")
                
            except Exception as e:
                print(f"    ❌ {path}: {str(e)}")
    
    def test_chrome_debug_protocol(self):
        """测试Chrome调试协议"""
        print(f"\n🔍 测试Chrome调试协议端点...")
        
        cdp_paths = [
            "/json",
            "/json/list",
            "/json/version",
            "/json/new",
            "/devtools",
            "/devtools/browser",
            "/devtools/page"
        ]
        
        for path in cdp_paths:
            try:
                url = f"{self.api_url}{path}"
                response = self.session.get(url, timeout=5)
                
                if response.status_code == 200:
                    print(f"  ✅ {url}: {response.status_code}")
                    try:
                        data = response.json()
                        print(f"    数据: {json.dumps(data, ensure_ascii=False)[:200]}...")
                    except:
                        print(f"    内容: {response.text[:100]}...")
                elif response.status_code != 404:
                    print(f"  ⚠️  {url}: {response.status_code}")
                
            except Exception as e:
                print(f"    ❌ {path}: {str(e)}")
    
    def test_direct_browser_control(self):
        """测试直接浏览器控制"""
        print(f"\n🔍 测试直接浏览器控制...")
        
        # 尝试通过不同的API格式控制浏览器
        api_formats = [
            # RPC风格
            {"method": "browser.list", "params": {}},
            {"jsonrpc": "2.0", "method": "browser.list", "id": 1},
            
            # REST风格
            {"action": "list", "resource": "browser"},
            {"cmd": "browser_list"},
            
            # 简单格式
            {"type": "browser", "action": "list"},
            {"command": "getBrowserList"}
        ]
        
        for api_format in api_formats:
            try:
                # 尝试POST到根路径
                response = self.session.post(self.api_url, json=api_format, timeout=5)
                if response.status_code == 200:
                    print(f"  ✅ API格式成功: {api_format}")
                    try:
                        data = response.json()
                        print(f"    返回: {json.dumps(data, ensure_ascii=False)[:200]}...")
                        return api_format  # 找到可用格式
                    except:
                        print(f"    返回: {response.text[:100]}...")
                        
            except Exception as e:
                continue
        
        return None
    
    def comprehensive_exploration(self):
        """综合探测"""
        print("🔧 比特指纹浏览器API综合探测")
        print("=" * 60)
        
        # 1. 测试根级端点
        self.test_root_endpoints()
        
        # 2. 测试POST方法
        self.test_post_methods()
        
        # 3. 测试WebSocket
        self.test_websocket_info()
        
        # 4. 测试Selenium端点
        self.test_selenium_endpoints()
        
        # 5. 测试Chrome调试协议
        self.test_chrome_debug_protocol()
        
        # 6. 测试直接浏览器控制
        working_format = self.test_direct_browser_control()
        
        if working_format:
            print(f"\n🎉 找到可用的API格式!")
            print(f"格式: {json.dumps(working_format, ensure_ascii=False)}")
            
            # 保存可用格式
            config = {
                "api_url": self.api_url,
                "working_format": working_format,
                "method": "POST"
            }
            
            with open("bitbrowser_working_config.json", "w") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print("配置已保存到: bitbrowser_working_config.json")
            return config
        else:
            print(f"\n❌ 未找到可用的API格式")
            print(f"💡 建议:")
            print(f"  1. 检查比特指纹浏览器版本")
            print(f"  2. 查看官方API文档")
            print(f"  3. 联系技术支持获取API信息")
            return None

def main():
    """主函数"""
    explorer = BitBrowserAPIExplorer()
    result = explorer.comprehensive_exploration()
    
    if result:
        print(f"\n🚀 可以继续测试浏览器连接!")
    else:
        print(f"\n🔍 需要更多信息来解决API连接问题")

if __name__ == "__main__":
    main()