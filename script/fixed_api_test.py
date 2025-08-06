#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复版API测试 - 尝试获取完整的浏览器列表
"""

import requests
import json

def test_browser_list_variations():
    """测试不同的浏览器列表获取方式"""
    print("🔧 修复版比特指纹浏览器API测试")
    print("=" * 50)
    
    api_url = "http://127.0.0.1:54345"
    api_token = "317f45bce167488a8eecf9c3e00d4d62"
    
    headers = {
        'x-api-key': api_token,
        'Content-Type': 'application/json'
    }
    
    # 测试各种参数组合
    test_params = [
        {"page": 1, "pageSize": 10},
        {"page": 1, "pageSize": 100},
        {"page": 1, "pageSize": 10, "status": ""},
        {"page": 1, "pageSize": 10, "status": "active"},
        {"page": 1, "pageSize": 10, "groupId": ""},
        {"page": 1, "pageSize": 10, "name": ""},
        {"page": 1, "pageSize": 10, "platform": ""},
        {"page": 0, "pageSize": 10},  # 尝试从0开始
    ]
    
    for i, params in enumerate(test_params, 1):
        print(f"\n测试 {i}: {params}")
        try:
            response = requests.post(f"{api_url}/browser/list", headers=headers, json=params)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    data = result.get("data", {})
                    browsers = data.get("list", [])
                    total = data.get("totalNum", 0)
                    
                    print(f"✅ 成功! 总数: {total}, 返回: {len(browsers)}")
                    
                    if browsers:
                        print("🎉 找到浏览器配置!")
                        for j, browser in enumerate(browsers):
                            name = browser.get("name", "未命名")
                            browser_id = browser.get("id", "无ID")
                            status = browser.get("status", "未知状态")
                            print(f"  {j+1}: {name} (ID: {browser_id}, 状态: {status})")
                        
                        # 保存成功的参数
                        with open("working_api_params.json", "w") as f:
                            json.dump(params, f, indent=2)
                        print(f"✅ 工作参数已保存到: working_api_params.json")
                        return browsers
                    else:
                        print(f"⚠️  总数{total}但列表为空")
                else:
                    print(f"❌ API返回失败: {result.get('msg')}")
            else:
                print(f"❌ HTTP错误: {response.text}")
                
        except Exception as e:
            print(f"❌ 异常: {str(e)}")
    
    print(f"\n🔍 所有测试完成，但未找到有效的浏览器列表")
    return []

def test_direct_browser_operations():
    """测试直接的浏览器操作"""
    print(f"\n" + "="*50)
    print("🔧 测试直接浏览器操作")
    print("="*50)
    
    api_url = "http://127.0.0.1:54345"
    api_token = "317f45bce167488a8eecf9c3e00d4d62"
    
    headers = {
        'x-api-key': api_token,
        'Content-Type': 'application/json'
    }
    
    # 如果你知道浏览器ID，可以直接测试打开
    # 从比特指纹浏览器界面可以看到ID
    test_operations = [
        ("/browser/list", {"page": 1, "pageSize": 100}),
        ("/browser/info", {"page": 1, "pageSize": 100}),
        ("/window/list", {"page": 1, "pageSize": 100}),
        ("/profile/list", {"page": 1, "pageSize": 100}),
    ]
    
    for endpoint, params in test_operations:
        print(f"\n测试端点: {endpoint}")
        try:
            response = requests.post(f"{api_url}{endpoint}", headers=headers, json=params)
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            else:
                print(f"错误响应: {response.text}")
                
        except Exception as e:
            print(f"异常: {str(e)}")

if __name__ == "__main__":
    browsers = test_browser_list_variations()
    
    if not browsers:
        test_direct_browser_operations()
        
        print(f"\n💡 建议:")
        print(f"1. 检查比特指纹浏览器中的配置是否真的存在")
        print(f"2. 尝试在比特指纹浏览器界面中查看配置ID")
        print(f"3. 确认API权限设置")
        print(f"4. 检查配置状态是否为激活状态")