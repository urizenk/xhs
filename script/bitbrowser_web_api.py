#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器Web API解析器
通过解析Web界面找到真正的API端点
"""

import requests
import re
import json
from bs4 import BeautifulSoup

class BitBrowserWebAPI:
    """比特指纹浏览器Web API解析器"""
    
    def __init__(self, base_url="http://127.0.0.1:54345"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_web_interface(self):
        """获取Web界面内容"""
        try:
            response = self.session.get(self.base_url)
            if response.status_code == 200:
                return response.text
            return None
        except Exception as e:
            print(f"❌ 获取Web界面失败: {str(e)}")
            return None
    
    def parse_api_endpoints(self, html_content):
        """解析HTML中的API端点"""
        print("🔍 解析Web界面中的API信息...")
        
        # 使用BeautifulSoup解析HTML
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 查找所有script标签
            scripts = soup.find_all('script')
            api_info = []
            
            for script in scripts:
                if script.string:
                    script_content = script.string
                    
                    # 查找API相关的URL
                    api_patterns = [
                        r'["\']([^"\']*api[^"\']*)["\']',
                        r'["\']([^"\']*browser[^"\']*)["\']',
                        r'["\']([^"\']*automation[^"\']*)["\']',
                        r'url\s*:\s*["\']([^"\']+)["\']',
                        r'endpoint\s*:\s*["\']([^"\']+)["\']',
                        r'fetch\s*\(\s*["\']([^"\']+)["\']'
                    ]
                    
                    for pattern in api_patterns:
                        matches = re.findall(pattern, script_content, re.IGNORECASE)
                        for match in matches:
                            if match.startswith('/') or match.startswith('http'):
                                api_info.append(match)
            
            # 去重并过滤
            unique_apis = list(set(api_info))
            filtered_apis = []
            
            for api in unique_apis:
                if any(keyword in api.lower() for keyword in ['api', 'browser', 'automation', 'list', 'create', 'open', 'close']):
                    filtered_apis.append(api)
            
            return filtered_apis
            
        except Exception as e:
            print(f"❌ 解析HTML失败: {str(e)}")
            return []
    
    def test_discovered_endpoints(self, endpoints):
        """测试发现的端点"""
        print("🧪 测试发现的API端点...")
        
        working_endpoints = []
        
        for endpoint in endpoints:
            try:
                # 构建完整URL
                if endpoint.startswith('http'):
                    url = endpoint
                elif endpoint.startswith('/'):
                    url = f"{self.base_url}{endpoint}"
                else:
                    url = f"{self.base_url}/{endpoint}"
                
                print(f"  测试: {url}")
                
                # 测试GET
                response = self.session.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"    ✅ GET成功")
                    working_endpoints.append({"url": url, "method": "GET", "status": response.status_code})
                    
                    try:
                        data = response.json()
                        print(f"    JSON: {json.dumps(data, ensure_ascii=False)[:100]}...")
                    except:
                        print(f"    内容: {response.text[:50]}...")
                
                # 测试POST
                response = self.session.post(url, timeout=5)
                if response.status_code == 200:
                    print(f"    ✅ POST成功")
                    working_endpoints.append({"url": url, "method": "POST", "status": response.status_code})
                elif response.status_code != 404:
                    print(f"    ⚠️  POST状态码: {response.status_code}")
                
            except Exception as e:
                print(f"    ❌ 异常: {str(e)}")
        
        return working_endpoints
    
    def scan_common_bitbrowser_endpoints(self):
        """扫描常见的比特指纹浏览器端点"""
        print("🔍 扫描常见比特指纹浏览器端点...")
        
        # 基于比特指纹浏览器的常见API路径
        common_endpoints = [
            # 比特指纹浏览器特有
            "/bitbrowser/api/browser/list",
            "/bitbrowser/browser/list", 
            "/bit/browser/list",
            "/browser/list",
            "/api/v1/browser/list",
            "/api/v2/browser/list",
            "/v1/browser/list",
            "/v2/browser/list",
            
            # 自动化相关
            "/automation/browser/list",
            "/auto/browser/list",
            "/selenium/browser/list",
            
            # RPC风格
            "/rpc/browser.list",
            "/jsonrpc",
            "/rpc",
            
            # 管理接口
            "/manage/browser/list",
            "/admin/browser/list",
            "/console/browser/list",
            
            # WebSocket相关
            "/ws/browser",
            "/websocket/browser",
            
            # 状态接口
            "/health",
            "/ping", 
            "/status",
            "/info",
            "/version"
        ]
        
        working = []
        for endpoint in common_endpoints:
            try:
                url = f"{self.base_url}{endpoint}"
                response = self.session.get(url, timeout=3)
                
                if response.status_code == 200:
                    print(f"  ✅ {endpoint}: 200")
                    working.append(endpoint)
                    
                    try:
                        data = response.json()
                        print(f"    数据: {json.dumps(data, ensure_ascii=False)[:100]}...")
                    except:
                        if "html" not in response.headers.get('content-type', '').lower():
                            print(f"    内容: {response.text[:50]}...")
                
                elif response.status_code not in [404, 405]:
                    print(f"  ⚠️  {endpoint}: {response.status_code}")
                    
            except Exception as e:
                continue
        
        return working
    
    def try_websocket_discovery(self):
        """尝试发现WebSocket端点"""
        print("🔍 尝试发现WebSocket端点...")
        
        try:
            import websocket
            
            ws_urls = [
                f"ws://127.0.0.1:54345/ws",
                f"ws://127.0.0.1:54345/websocket", 
                f"ws://127.0.0.1:54345/browser/ws",
                f"ws://127.0.0.1:54345/api/ws"
            ]
            
            for ws_url in ws_urls:
                try:
                    ws = websocket.create_connection(ws_url, timeout=3)
                    print(f"  ✅ WebSocket连接成功: {ws_url}")
                    
                    # 尝试发送测试消息
                    test_messages = [
                        '{"method": "browser.list"}',
                        '{"action": "list", "resource": "browser"}',
                        '{"cmd": "getBrowserList"}'
                    ]
                    
                    for msg in test_messages:
                        ws.send(msg)
                        try:
                            response = ws.recv()
                            print(f"    响应: {response[:100]}...")
                            break
                        except:
                            continue
                    
                    ws.close()
                    return ws_url
                    
                except Exception as e:
                    continue
                    
        except ImportError:
            print("  ⚠️  需要安装websocket-client: pip install websocket-client")
        except Exception as e:
            print(f"  ❌ WebSocket测试失败: {str(e)}")
        
        return None
    
    def comprehensive_analysis(self):
        """综合分析"""
        print("🔧 比特指纹浏览器Web API综合分析")
        print("=" * 60)
        
        # 1. 获取Web界面
        html_content = self.get_web_interface()
        if not html_content:
            print("❌ 无法获取Web界面")
            return None
        
        print("✅ 成功获取Web界面")
        
        # 2. 解析API端点
        discovered_endpoints = self.parse_api_endpoints(html_content)
        if discovered_endpoints:
            print(f"🔍 从Web界面发现 {len(discovered_endpoints)} 个可能的端点:")
            for endpoint in discovered_endpoints:
                print(f"  - {endpoint}")
        
        # 3. 扫描常见端点
        common_working = self.scan_common_bitbrowser_endpoints()
        
        # 4. 测试发现的端点
        if discovered_endpoints:
            working_discovered = self.test_discovered_endpoints(discovered_endpoints)
        else:
            working_discovered = []
        
        # 5. 尝试WebSocket
        ws_endpoint = self.try_websocket_discovery()
        
        # 汇总结果
        result = {
            "base_url": self.base_url,
            "web_interface_available": True,
            "discovered_endpoints": discovered_endpoints,
            "working_endpoints": common_working + working_discovered,
            "websocket_endpoint": ws_endpoint
        }
        
        if result["working_endpoints"] or ws_endpoint:
            print(f"\n🎉 找到可用的API端点!")
            if result["working_endpoints"]:
                print("HTTP端点:")
                for ep in result["working_endpoints"]:
                    if isinstance(ep, dict):
                        print(f"  - {ep['url']} ({ep['method']})")
                    else:
                        print(f"  - {self.base_url}{ep}")
            
            if ws_endpoint:
                print(f"WebSocket端点: {ws_endpoint}")
            
            # 保存结果
            with open("bitbrowser_analysis_result.json", "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print("分析结果已保存到: bitbrowser_analysis_result.json")
        else:
            print(f"\n❌ 未找到可用的API端点")
            print("💡 建议:")
            print("  1. 查看比特指纹浏览器官方文档")
            print("  2. 检查是否需要特殊的认证方式")
            print("  3. 尝试联系技术支持")
        
        return result

def main():
    """主函数"""
    analyzer = BitBrowserWebAPI()
    result = analyzer.comprehensive_analysis()

if __name__ == "__main__":
    main()