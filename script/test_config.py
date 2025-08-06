#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器对接测试配置文件
测试5个小红书账号的自动化功能
"""

import json
import os
from datetime import datetime

# 测试账号配置
TEST_ACCOUNTS = [
    {
        "profile_id": "xhs_test_001",
        "bit_browser_profile_id": "profile_001",  # 比特指纹浏览器配置ID
        "username": "test_account_1",
        "status": "active",
        "last_used": 0,
        "cooldown": 1800,  # 30分钟冷却
        "notes": "测试账号1 - 美妆博主人设",
        "tags": ["美妆", "护肤", "化妆品"],
        "interaction_limits": {
            "daily_likes": 50,
            "daily_comments": 20,
            "daily_follows": 10
        }
    },
    {
        "profile_id": "xhs_test_002", 
        "bit_browser_profile_id": "profile_002",
        "username": "test_account_2",
        "status": "active",
        "last_used": 0,
        "cooldown": 1800,
        "notes": "测试账号2 - 穿搭时尚人设",
        "tags": ["穿搭", "时尚", "搭配"],
        "interaction_limits": {
            "daily_likes": 45,
            "daily_comments": 18,
            "daily_follows": 8
        }
    },
    {
        "profile_id": "xhs_test_003",
        "bit_browser_profile_id": "profile_003", 
        "username": "test_account_3",
        "status": "active",
        "last_used": 0,
        "cooldown": 1800,
        "notes": "测试账号3 - 生活分享人设",
        "tags": ["生活", "美食", "旅行"],
        "interaction_limits": {
            "daily_likes": 40,
            "daily_comments": 15,
            "daily_follows": 12
        }
    },
    {
        "profile_id": "xhs_test_004",
        "bit_browser_profile_id": "profile_004",
        "username": "test_account_4", 
        "status": "active",
        "last_used": 0,
        "cooldown": 1800,
        "notes": "测试账号4 - 健身运动人设",
        "tags": ["健身", "运动", "减肥"],
        "interaction_limits": {
            "daily_likes": 35,
            "daily_comments": 12,
            "daily_follows": 6
        }
    },
    {
        "profile_id": "xhs_test_005",
        "bit_browser_profile_id": "profile_005",
        "username": "test_account_5",
        "status": "active", 
        "last_used": 0,
        "cooldown": 1800,
        "notes": "测试账号5 - 数码科技人设",
        "tags": ["数码", "科技", "手机"],
        "interaction_limits": {
            "daily_likes": 30,
            "daily_comments": 10,
            "daily_follows": 5
        }
    }
]

# 比特指纹浏览器配置
BIT_BROWSER_PROFILES = [
    {
        "profile_id": "profile_001",
        "fingerprint": {
            "os": "Windows 10",
            "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "resolution": "1920x1080",
            "timezone": "Asia/Shanghai",
            "language": "zh-CN,zh;q=0.9",
            "webgl_vendor": "Google Inc. (NVIDIA)",
            "webgl_renderer": "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "canvas_fingerprint": "random_001"
        },
        "proxy": {
            "type": "http",
            "host": "127.0.0.1",
            "port": "8001",
            "username": "",
            "password": ""
        }
    },
    {
        "profile_id": "profile_002",
        "fingerprint": {
            "os": "macOS Monterey",
            "ua": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "resolution": "1440x900", 
            "timezone": "Asia/Tokyo",
            "language": "zh-CN,en;q=0.9",
            "webgl_vendor": "Apple Inc.",
            "webgl_renderer": "Apple GPU",
            "canvas_fingerprint": "random_002"
        },
        "proxy": {
            "type": "http",
            "host": "127.0.0.1", 
            "port": "8002",
            "username": "",
            "password": ""
        }
    },
    {
        "profile_id": "profile_003",
        "fingerprint": {
            "os": "Windows 11",
            "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "resolution": "1366x768",
            "timezone": "Asia/Singapore", 
            "language": "zh-CN,zh;q=0.8,en;q=0.7",
            "webgl_vendor": "Google Inc. (AMD)",
            "webgl_renderer": "ANGLE (AMD, AMD Radeon RX 6600 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "canvas_fingerprint": "random_003"
        },
        "proxy": {
            "type": "http",
            "host": "127.0.0.1",
            "port": "8003", 
            "username": "",
            "password": ""
        }
    },
    {
        "profile_id": "profile_004",
        "fingerprint": {
            "os": "Ubuntu 20.04",
            "ua": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "resolution": "1600x900",
            "timezone": "Asia/Seoul",
            "language": "zh-CN,ko;q=0.9,en;q=0.8",
            "webgl_vendor": "Mesa",
            "webgl_renderer": "Mesa DRI Intel(R) UHD Graphics 620 (KBL GT2)",
            "canvas_fingerprint": "random_004"
        },
        "proxy": {
            "type": "http",
            "host": "127.0.0.1",
            "port": "8004",
            "username": "",
            "password": ""
        }
    },
    {
        "profile_id": "profile_005", 
        "fingerprint": {
            "os": "Windows 10",
            "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "resolution": "1280x720",
            "timezone": "Asia/Hong_Kong",
            "language": "zh-HK,zh;q=0.9,en;q=0.8",
            "webgl_vendor": "Google Inc. (Intel)",
            "webgl_renderer": "ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)",
            "canvas_fingerprint": "random_005"
        },
        "proxy": {
            "type": "http",
            "host": "127.0.0.1",
            "port": "8005",
            "username": "",
            "password": ""
        }
    }
]

# 测试关键词配置
TEST_KEYWORDS = [
    # 美妆类
    "口红推荐", "粉底液测评", "眼影盘", "化妆教程", "护肤品", 
    # 穿搭类  
    "秋冬穿搭", "显瘦搭配", "职场穿搭", "约会穿搭", "韩系穿搭",
    # 生活类
    "早餐推荐", "家居好物", "生活好物", "学习用品", "旅行攻略",
    # 健身类
    "减肥方法", "健身教程", "瑜伽动作", "跑步技巧", "健身器材",
    # 数码类
    "手机推荐", "耳机测评", "数码好物", "软件推荐", "电脑配置"
]

# 测试评论内容 - 按人设分类
TEST_COMMENTS = {
    "美妆": [
        "这个色号好好看！求链接🔗",
        "姐妹这个牌子怎么样？适合干皮吗？",
        "看起来效果不错，收藏了！💕",
        "请问这个遮瑕效果怎么样？",
        "博主皮肤状态好好，羡慕💅",
        "这个妆容太美了，学起来！"
    ],
    "穿搭": [
        "这套搭配好有feel，在哪买的？",
        "博主身材比例太好了吧！",
        "这个色彩搭配绝了👗",
        "求同款链接！看上了那件外套",
        "这样搭配显高又显瘦！",
        "学到了，马上试试这个搭配"
    ],
    "生活": [
        "生活太有仪式感了！✨",
        "这个推荐很实用，谢谢分享",
        "看起来就很有生活品质感",
        "求购买链接！种草了🌱",
        "这样的生活我也想要",
        "太有用了，收藏起来慢慢看"
    ],
    "健身": [
        "这个动作标准吗？求指导💪",
        "坚持多久能看到效果？",
        "动作好专业，学到了！",
        "这个强度适合新手吗？",
        "效果真的这么好吗？想试试",
        "博主身材太好了，目标！"
    ],
    "数码": [
        "这个配置性价比怎么样？",
        "用了多久了？稳定性如何？",
        "和XX对比哪个更好？",
        "这个价格值得入手吗？📱",
        "求详细测评，想买同款",
        "功能介绍很详细，谢谢分享"
    ]
}

# 艾特用户配置
AT_USERS = [
    "@小红薯好物推荐",
    "@种草小分队", 
    "@好物分享官",
    "@美妆达人",
    "@穿搭博主",
    "@生活记录者"
]

def create_test_configs():
    """创建测试配置文件"""
    
    # 创建测试账号配置
    with open('config/test_accounts.json', 'w', encoding='utf-8') as f:
        json.dump(TEST_ACCOUNTS, f, ensure_ascii=False, indent=2)
    
    # 创建比特指纹浏览器配置
    with open('config/test_bit_profiles.json', 'w', encoding='utf-8') as f:
        json.dump(BIT_BROWSER_PROFILES, f, ensure_ascii=False, indent=2)
    
    # 创建测试关键词
    with open('config/test_keywords.txt', 'w', encoding='utf-8') as f:
        for keyword in TEST_KEYWORDS:
            f.write(keyword + '\n')
    
    # 创建测试评论配置
    test_actions = {
        "comments_by_category": TEST_COMMENTS,
        "at_users": AT_USERS,
        "search_delays": {"min": 3, "max": 8},
        "interaction_delays": {
            "like": [2, 6],
            "comment": [8, 15], 
            "follow": [10, 25],
            "scroll": [1, 3]
        },
        "daily_limits": {
            "max_interactions_per_account": 100,
            "max_keywords_per_account": 5,
            "max_notes_per_keyword": 3
        }
    }
    
    with open('config/test_actions.json', 'w', encoding='utf-8') as f:
        json.dump(test_actions, f, ensure_ascii=False, indent=2)
    
    print("✅ 测试配置文件已创建完成！")
    print("📁 文件列表:")
    print("  - config/test_accounts.json (测试账号配置)")
    print("  - config/test_bit_profiles.json (比特指纹浏览器配置)")
    print("  - config/test_keywords.txt (测试关键词)")
    print("  - config/test_actions.json (测试动作配置)")

if __name__ == "__main__":
    create_test_configs()