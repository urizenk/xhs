#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最基础的比特指纹浏览器API测试
"""

import requests
import json

def test_basic_connection():
    """基础连接测试"""
    print("🔧 比特指纹浏览器基础API测试")
    print("=" * 50)
    
    api_url = "http://127.0.0.1:54345"
    api_token = "317f45bce167488a8eecf9c3e00d4d62"
    
    # 测试1: 不带任何参数
    print("测试1: GET /browser/list (无参数)")
    try:
        response = requests.get(f"{api_url}/browser/list")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
    except Exception as e:
        print(f"异常: {str(e)}")
    
    print("\n" + "-"*30)
    
    # 测试2: POST 无参数
    print("测试2: POST /browser/list (无参数)")
    try:
        response = requests.post(f"{api_url}/browser/list")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
    except Exception as e:
        print(f"异常: {str(e)}")
    
    print("\n" + "-"*30)
    
    # 测试3: 带Token头
    print("测试3: POST /browser/list (带Token)")
    try:
        headers = {
            'x-api-key': api_token,
            'Content-Type': 'application/json'
        }
        response = requests.post(f"{api_url}/browser/list", headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
    except Exception as e:
        print(f"异常: {str(e)}")
    
    print("\n" + "-"*30)
    
    # 测试4: 带分页参数
    print("测试4: POST /browser/list (带分页参数)")
    try:
        headers = {
            'x-api-key': api_token,
            'Content-Type': 'application/json'
        }
        data = {"page": 1, "pageSize": 10}
        response = requests.post(f"{api_url}/browser/list", headers=headers, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"JSON解析成功:")
                print(json.dumps(result, indent=2, ensure_ascii=False))
            except:
                print("JSON解析失败")
                
    except Exception as e:
        print(f"异常: {str(e)}")
    
    print("\n" + "-"*30)
    
    # 测试5: 尝试其他端点
    other_endpoints = ["/browser", "/api/browser/list", "/browser/status"]
    
    for endpoint in other_endpoints:
        print(f"测试: POST {endpoint}")
        try:
            headers = {
                'x-api-key': api_token,
                'Content-Type': 'application/json'
            }
            response = requests.post(f"{api_url}{endpoint}", headers=headers)
            print(f"  状态码: {response.status_code}")
            if response.status_code != 404:
                print(f"  响应: {response.text[:100]}...")
        except Exception as e:
            print(f"  异常: {str(e)}")
    
    print("\n" + "="*50)
    print("🔍 请检查上面的测试结果，找出哪个方法有效")

if __name__ == "__main__":
    test_basic_connection()