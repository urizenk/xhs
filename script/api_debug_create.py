#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器创建配置API调试
"""

import requests
import json

class APIDebugCreate:
    """API创建调试器"""
    
    def __init__(self):
        self.api_url = "http://127.0.0.1:54345"
        self.api_token = "317f45bce167488a8eecf9c3e00d4d62"
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_token,
            'Content-Type': 'application/json'
        })
    
    def test_all_create_endpoints(self):
        """测试所有可能的创建端点"""
        print("🔍 测试比特指纹浏览器创建配置API端点")
        print("=" * 60)
        
        # 可能的创建端点
        create_endpoints = [
            "/browser/create",
            "/api/browser/create",
            "/browser/add",
            "/api/browser/add",
            "/window/create",
            "/api/window/create",
            "/profile/create",
            "/api/profile/create",
            "/browser/new",
            "/api/browser/new"
        ]
        
        # 测试配置数据
        test_data = {
            "name": "测试配置API",
            "domain_name": "www.xiaohongshu.com",
            "open_urls": ["https://www.xiaohongshu.com"]
        }
        
        working_endpoints = []
        
        for endpoint in create_endpoints:
            print(f"\n🧪 测试端点: {endpoint}")
            
            try:
                # 测试POST请求
                response = self.session.post(f"{self.api_url}{endpoint}", json=test_data)
                
                print(f"  状态码: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        result = response.json()
                        print(f"  ✅ 成功响应!")
                        print(f"  返回数据: {json.dumps(result, indent=2, ensure_ascii=False)}")
                        working_endpoints.append(endpoint)
                    except:
                        print(f"  ✅ 成功响应 (非JSON): {response.text[:100]}...")
                        working_endpoints.append(endpoint)
                        
                elif response.status_code == 400:
                    print(f"  ⚠️  参数错误 (400)")
                    try:
                        error_info = response.json()
                        print(f"  错误信息: {json.dumps(error_info, ensure_ascii=False)}")
                    except:
                        print(f"  错误信息: {response.text[:100]}...")
                        
                elif response.status_code == 401:
                    print(f"  🔑 认证失败 (401)")
                    
                elif response.status_code == 404:
                    print(f"  ❌ 端点不存在 (404)")
                    
                elif response.status_code == 429:
                    print(f"  ⏰ 请求过频 (429)")
                    
                else:
                    print(f"  ⚠️  其他状态码: {response.status_code}")
                    print(f"  响应内容: {response.text[:100]}...")
                
            except Exception as e:
                print(f"  ❌ 请求异常: {str(e)}")
        
        if working_endpoints:
            print(f"\n🎉 找到可用的创建端点:")
            for endpoint in working_endpoints:
                print(f"  ✅ {endpoint}")
        else:
            print(f"\n❌ 未找到可用的创建端点")
            
        return working_endpoints
    
    def test_different_data_formats(self):
        """测试不同的数据格式"""
        print(f"\n🔍 测试不同的数据格式")
        print("=" * 40)
        
        endpoint = "/browser/create"  # 使用最常见的端点
        
        # 不同的数据格式
        data_formats = [
            # 格式1: 简单格式
            {
                "name": "测试格式1",
                "url": "https://www.xiaohongshu.com"
            },
            
            # 格式2: 详细格式
            {
                "name": "测试格式2",
                "domain_name": "www.xiaohongshu.com",
                "open_urls": ["https://www.xiaohongshu.com"],
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "resolution": "1280x720"
            },
            
            # 格式3: 最小格式
            {
                "name": "测试格式3"
            },
            
            # 格式4: 包含更多字段
            {
                "name": "测试格式4",
                "domain_name": "www.xiaohongshu.com",
                "open_urls": ["https://www.xiaohongshu.com"],
                "proxy_method": 1,
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "resolution": "1280x720",
                "timezone": "Asia/Shanghai",
                "language": "zh-CN,zh;q=0.9"
            }
        ]
        
        for i, data in enumerate(data_formats, 1):
            print(f"\n📝 测试数据格式 {i}:")
            print(f"  数据: {json.dumps(data, ensure_ascii=False)}")
            
            try:
                response = self.session.post(f"{self.api_url}{endpoint}", json=data)
                print(f"  状态码: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        result = response.json()
                        print(f"  ✅ 格式 {i} 成功!")
                        print(f"  返回: {json.dumps(result, ensure_ascii=False)}")
                        return data  # 返回成功的格式
                    except:
                        print(f"  ✅ 格式 {i} 成功 (非JSON)")
                        return data
                        
                elif response.status_code == 400:
                    try:
                        error_info = response.json()
                        print(f"  ❌ 格式错误: {json.dumps(error_info, ensure_ascii=False)}")
                    except:
                        print(f"  ❌ 格式错误: {response.text[:100]}")
                        
                else:
                    print(f"  ⚠️  状态码: {response.status_code}")
                    
            except Exception as e:
                print(f"  ❌ 异常: {str(e)}")
        
        return None
    
    def get_browser_list_first(self):
        """先获取浏览器列表，了解数据结构"""
        print(f"\n📋 获取现有浏览器列表")
        print("=" * 30)
        
        try:
            response = self.session.post(f"{self.api_url}/browser/list")
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browsers = result.get("data", [])
                    print(f"✅ 获取到 {len(browsers)} 个现有配置")
                    
                    if browsers:
                        print(f"\n现有配置示例:")
                        example = browsers[0]
                        print(f"数据结构: {json.dumps(example, indent=2, ensure_ascii=False)}")
                        
                        # 分析字段
                        print(f"\n📊 配置字段分析:")
                        for key, value in example.items():
                            print(f"  {key}: {type(value).__name__} = {str(value)[:50]}...")
                    
                    return browsers
                else:
                    print(f"❌ 获取失败: {result.get('msg')}")
            else:
                print(f"❌ API调用失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 异常: {str(e)}")
        
        return []
    
    def comprehensive_debug(self):
        """综合调试"""
        print("🔧 比特指纹浏览器创建配置API综合调试")
        print("=" * 60)
        
        # 1. 先获取现有配置，了解数据结构
        browsers = self.get_browser_list_first()
        
        # 2. 测试所有创建端点
        working_endpoints = self.test_all_create_endpoints()
        
        # 3. 如果有可用端点，测试不同数据格式
        if working_endpoints:
            working_format = self.test_different_data_formats()
            
            if working_format:
                print(f"\n🎉 找到可用的创建方案!")
                print(f"端点: {working_endpoints[0]}")
                print(f"数据格式: {json.dumps(working_format, indent=2, ensure_ascii=False)}")
                
                # 保存配置
                config = {
                    "api_url": self.api_url,
                    "create_endpoint": working_endpoints[0],
                    "data_format": working_format,
                    "working": True
                }
                
                with open("bitbrowser_create_config.json", "w", encoding="utf-8") as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
                
                print(f"配置已保存到: bitbrowser_create_config.json")
                return config
        
        print(f"\n❌ 未找到可用的创建配置方案")
        print(f"💡 建议:")
        print(f"  1. 检查比特指纹浏览器版本")
        print(f"  2. 查看官方API文档")
        print(f"  3. 手动创建配置文件")
        
        return None

def main():
    """主函数"""
    debugger = APIDebugCreate()
    result = debugger.comprehensive_debug()
    
    if result:
        print(f"\n🚀 调试成功！可以继续自动化测试")
    else:
        print(f"\n🔧 需要手动创建配置文件")

if __name__ == "__main__":
    main()