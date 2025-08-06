#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置Cookie到系统中
"""

import json
import os

def setup_cookies():
    """设置Cookie配置"""
    
    # Cookie数据
    cookies_data = [
        {
            "id": 1,
            "name": "账号1",
            "cookie": "a1=1987a9ed9b8de11xlakapapjbmempg0uce147kh7d50000223082; webId=qpelsqp25rgwut4gxgwnwchqx9eg5twb; xsecappid=xhs-pc-web; web_session=040069b90b9b1926fbf2355ca73a4ba6216115;",
            "session": "session.1753491524892326758132",
            "status": "active"
        },
        {
            "id": 2,
            "name": "账号2", 
            "cookie": "a1=1987a9f61eaazs812zzm5qg2pzcv3kuomqv295pld50000631517; webId=lqobp4cad3oecxrrouni3rrkfyj8r2yl; xsecappid=xhs-pc-web; web_session=040069b90b900c68ffa61e5ca73a4bb5247c0a;",
            "session": "session.1753491470307631200284",
            "status": "active"
        },
        {
            "id": 3,
            "name": "账号3",
            "cookie": "a1=1987a9f3bcf11qx78r7br2sntqor8qupcgg3tcaog50000318089; webId=6dc0ob6o8izwodsu0i35z867oazh8y5s; xsecappid=xhs-pc-web; web_session=040069b90b94d75cd8f9045ca73a4b1113bf9b;",
            "session": "session.1753491508709320684649", 
            "status": "active"
        },
        {
            "id": 4,
            "name": "账号4",
            "cookie": "a1=1987a9f09d9znv5dy8581ehqfeidwmo41x6ujvr8i50000338721; webId=iwfaakvae7wzmb21c3v7zgco6khidl3l; xsecappid=xhs-pc-web; web_session=040069b90b8e293c7bc4325ca73a4b2538b13a;",
            "session": "",
            "status": "active"
        },
        {
            "id": 5,
            "name": "账号5",
            "cookie": "a1=1987a9eedf4b0kudc417u5418slwrvafpz2zp452g50000243426; webId=910js1wckuz2n4y9qspwf1qsplr73t2c; xsecappid=xhs-pc-web; web_session=040069b90b910068fe87325ca73a4baad34c3a;",
            "session": "",
            "status": "active"
        }
    ]
    
    # 更新accounts.json
    accounts_config = []
    for cookie_data in cookies_data:
        account = {
            "id": cookie_data["id"],
            "name": cookie_data["name"],
            "platform": "xiaohongshu",
            "cookies": cookie_data["cookie"],
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "proxy": "",
            "status": cookie_data["status"],
            "last_active": "",
            "notes": f"Session: {cookie_data['session']}" if cookie_data['session'] else ""
        }
        accounts_config.append(account)
    
    # 保存到accounts.json
    accounts_file = os.path.join("config", "accounts.json")
    with open(accounts_file, 'w', encoding='utf-8') as f:
        json.dump(accounts_config, f, indent=2, ensure_ascii=False)
    
    print("✅ Cookie配置已更新到 config/accounts.json")
    print(f"📝 共配置了 {len(accounts_config)} 个账号")
    
    # 显示配置信息
    for account in accounts_config:
        print(f"🔹 {account['name']} (ID: {account['id']}) - {account['status']}")
        if account['notes']:
            print(f"   📋 {account['notes']}")
    
    return accounts_config

def update_test_config():
    """更新测试配置"""
    
    # 更新关键词配置
    keywords = [
        "重庆旅游",
        "重庆美食", 
        "重庆景点",
        "重庆攻略",
        "重庆打卡"
    ]
    
    keywords_file = os.path.join("config", "keywords.txt")
    with open(keywords_file, 'w', encoding='utf-8') as f:
        for keyword in keywords:
            f.write(keyword + '\n')
    
    print(f"✅ 关键词配置已更新: {', '.join(keywords)}")
    
    # 更新动作配置
    actions_config = {
        "like": {
            "enabled": True,
            "probability": 0.8,
            "delay_range": [1, 3]
        },
        "comment": {
            "enabled": True,
            "probability": 0.6,
            "delay_range": [2, 5],
            "templates": [
                "太棒了！{emoji}",
                "好厉害！{emoji}",
                "学到了{emoji}",
                "收藏了{emoji}",
                "赞一个{emoji}"
            ],
            "emojis": ["👍", "❤️", "😍", "🔥", "💯", "✨"]
        },
        "follow": {
            "enabled": True,
            "probability": 0.3,
            "delay_range": [1, 2]
        },
        "share": {
            "enabled": False,
            "probability": 0.1,
            "delay_range": [1, 2]
        }
    }
    
    actions_file = os.path.join("config", "actions.json")
    with open(actions_file, 'w', encoding='utf-8') as f:
        json.dump(actions_config, f, indent=2, ensure_ascii=False)
    
    print("✅ 动作配置已更新")
    
    return actions_config

if __name__ == "__main__":
    print("🚀 开始配置Cookie和测试参数...")
    print()
    
    # 确保config目录存在
    os.makedirs("config", exist_ok=True)
    
    # 设置Cookie
    accounts = setup_cookies()
    print()
    
    # 更新测试配置
    update_test_config()
    print()
    
    print("🎉 配置完成！现在可以开始测试自动化功能了")
    print()
    print("📋 下一步操作:")
    print("1. 确保BitBrowser已启动")
    print("2. 运行: python xhs_cookie_automation.py")
    print("3. 或在Electron界面中点击'开始任务'")