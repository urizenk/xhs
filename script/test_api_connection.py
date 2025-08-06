#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试比特指纹浏览器API连接
"""

import requests
import json

def test_bit_browser_api():
    """测试API连接"""
    api_urls = [
        "http://127.0.0.1:54345",
        "http://localhost:54345", 
        "http://127.0.0.1:50325",
        "http://127.0.0.1:35555"
    ]
    
    print("🔍 测试比特指纹浏览器API连接...")
    
    for api_url in api_urls:
        try:
            print(f"\n测试地址: {api_url}")
            
            # 测试多个API端点
            endpoints = ["/browser/list", "/api/browser/list", "/browser", "/api/status"]
            
            for endpoint in endpoints:
                print(f"  测试端点: {endpoint}")
                response = requests.get(f"{api_url}{endpoint}", timeout=5)
                
                if response.status_code == 200:
                    print(f"  ✅ 端点 {endpoint} 连接成功！")
                    break
                else:
                    print(f"  ❌ 端点 {endpoint} 失败，状态码: {response.status_code}")
            
            if response.status_code != 200:
                continue
            
            if response.status_code == 200:
                print(f"✅ API连接成功！")
                print(f"   地址: {api_url}")
                print(f"   状态码: {response.status_code}")
                
                try:
                    data = response.json()
                    print(f"   返回数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
                except:
                    print(f"   返回内容: {response.text}")
                
                return api_url
            else:
                print(f"❌ 连接失败，状态码: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print(f"❌ 无法连接到 {api_url}")
        except requests.exceptions.Timeout:
            print(f"❌ 连接超时 {api_url}")
        except Exception as e:
            print(f"❌ 连接异常: {str(e)}")
    
    print(f"\n🚫 所有API地址都无法连接")
    print(f"💡 请确认：")
    print(f"   1. 比特指纹浏览器是否正在运行")
    print(f"   2. API服务是否已启动")
    print(f"   3. 防火墙是否阻止了连接")
    
    return None

if __name__ == "__main__":
    test_bit_browser_api()