#!/usr/bin/env python3
"""
检查Cookie有效性
"""
import requests
import json

def check_cookie_validity():
    """检查Cookie是否有效"""
    
    # 账号5的Cookie
    cookies_string = "a1=18ce70c9de8s8s7xlkp9u9o7c4u6pcp9x3m1uj8a850000151304; abRequestId=4ee27a65-82e9-5ce7-a53e-c2a26a4e23ed; access-token-creator.xiaohongshu.com=customer.creator.AT-c7b81a70bb5141b09b07651ce2bb55db-c46f57a7b3704cd282eabfaac7cd9476; acw_tc=0a611c3117360226159823063e5651a5ef0f1736cddd94e9fa4dd5e9be2040; customer-sso-sid=66bfe1b400000000010095c4; customerClientId=393275672281686; galaxy.creator.beaker.session.id=1736022615925011045382; galaxy_creator_session_id=1736022615925011045382; gid=yYWfKdKfKJDSyYWfKdKfq1hAf1CMC8SJJTqlKiyl4x3lKJ28KTIySJ888Jj88ySq; loadts=1736022614; sec_poison_id=f81ccf8b-cfc1-44d3-b5f8-01ad7bc1dba7; unread={%22ub%22:%2266bfe1b400000000010095c4%22%2C%22ue%22:%221736022657%22%2C%22uc%22:0}; webBuild=4.48.1; webId=a7b3c7a2abd7b0c7830db88b0da85b54; web_session=040069b441b0434fe9ed5d7824e964e8c8f5d9; websectiga=c82c9c4f6066a90ad4cf99c71c1e4e5825bd82dd7b8eb5b94e6b2ad91b0b4ca8; x-user-id-creator.xiaohongshu.com=66bfe1b400000000010095c4; xsecappid=xhs-pc-web"
    
    # 解析Cookie为字典
    cookies_dict = {}
    for cookie_pair in cookies_string.split('; '):
        if '=' in cookie_pair:
            name, value = cookie_pair.split('=', 1)
            cookies_dict[name.strip()] = value.strip()
    
    print("🍪 检查Cookie有效性...")
    print(f"📋 共有 {len(cookies_dict)} 个Cookie")
    
    # 设置请求头
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': 'https://www.xiaohongshu.com/',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    session = requests.Session()
    session.headers.update(headers)
    
    # 设置Cookie
    for name, value in cookies_dict.items():
        session.cookies.set(name, value, domain='.xiaohongshu.com')
    
    try:
        # 1. 测试访问首页
        print("🔍 测试访问首页...")
        response = session.get("https://www.xiaohongshu.com/explore", timeout=10)
        print(f"首页状态码: {response.status_code}")
        
        if "登录" in response.text:
            print("❌ 首页显示需要登录")
        else:
            print("✅ 首页访问正常")
        
        # 2. 测试访问个人资料API
        print("🔍 测试访问个人资料API...")
        api_response = session.get("https://edith.xiaohongshu.com/api/sns/web/v1/user/me", timeout=10)
        print(f"个人资料API状态码: {api_response.status_code}")
        
        if api_response.status_code == 200:
            try:
                data = api_response.json()
                if data.get("success"):
                    print("✅ 个人资料API访问成功，Cookie有效！")
                    user_info = data.get("data", {})
                    if user_info:
                        print(f"👤 用户信息: {json.dumps(user_info, ensure_ascii=False, indent=2)}")
                    return True
                else:
                    print(f"❌ 个人资料API返回失败: {data}")
            except json.JSONDecodeError:
                print("❌ 个人资料API返回非JSON格式")
        else:
            print(f"❌ 个人资料API访问失败，状态码: {api_response.status_code}")
        
        # 3. 检查关键Cookie
        print("🔍 检查关键Cookie...")
        key_cookies = ['web_session', 'customer-sso-sid', 'x-user-id-creator.xiaohongshu.com']
        for key in key_cookies:
            if key in cookies_dict:
                print(f"✅ 关键Cookie存在: {key}")
            else:
                print(f"❌ 关键Cookie缺失: {key}")
        
        return False
        
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

if __name__ == "__main__":
    is_valid = check_cookie_validity()
    if is_valid:
        print("\n🎉 Cookie验证成功！可以继续自动化测试。")
    else:
        print("\n❌ Cookie可能已过期，需要重新获取。")