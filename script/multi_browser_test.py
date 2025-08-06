#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多浏览器实例测试 - 模拟5个不同账号
不依赖比特指纹浏览器API，使用Chrome的多用户配置
"""

import os
import time
import random
import json
import threading
from datetime import datetime
from direct_browser_test import DirectXHSAutomator

class MultiBrowserTester:
    """多浏览器测试器"""
    
    def __init__(self):
        self.accounts = [
            {"name": "test_account_1", "keywords": ["美妆", "护肤"]},
            {"name": "test_account_2", "keywords": ["穿搭", "时尚"]},
            {"name": "test_account_3", "keywords": ["生活", "美食"]},
            {"name": "test_account_4", "keywords": ["健身", "运动"]},
            {"name": "test_account_5", "keywords": ["数码", "科技"]}
        ]
        self.results = {}
    
    def run_single_account_test(self, account):
        """运行单个账号测试"""
        account_name = account["name"]
        keywords = account["keywords"]
        
        print(f"\n🚀 开始测试账号: {account_name}")
        
        try:
            automator = DirectXHSAutomator()
            driver = automator.create_driver(account_name)
            
            # 打开小红书
            driver.get(automator.base_url)
            time.sleep(3)
            
            # 检查登录状态
            if automator._check_login_required(driver):
                print(f"⚠️  账号 {account_name} 需要登录")
                input(f"请在 {account_name} 浏览器窗口中完成登录，然后按回车继续...")
            
            # 测试关键词搜索
            for keyword in keywords:
                success = automator._test_search(driver, keyword)
                if success:
                    print(f"✅ {account_name} - 关键词 {keyword} 测试成功")
                else:
                    print(f"❌ {account_name} - 关键词 {keyword} 测试失败")
                
                time.sleep(random.uniform(5, 10))
            
            # 测试基本互动
            automator._test_basic_interactions(driver)
            
            self.results[account_name] = "success"
            print(f"✅ 账号 {account_name} 测试完成")
            
            input(f"按回车关闭 {account_name} 浏览器...")
            driver.quit()
            
        except Exception as e:
            print(f"❌ 账号 {account_name} 测试失败: {str(e)}")
            self.results[account_name] = f"failed: {str(e)}"
    
    def run_sequential_test(self):
        """顺序运行多账号测试"""
        print("🤖 开始多账号顺序测试")
        print("=" * 60)
        
        for account in self.accounts:
            self.run_single_account_test(account)
            
            # 账号间延迟
            if account != self.accounts[-1]:  # 不是最后一个账号
                delay = random.uniform(30, 60)
                print(f"⏰ 等待 {delay:.1f} 秒后测试下一个账号...")
                time.sleep(delay)
        
        self.print_summary()
    
    def run_parallel_test(self):
        """并行运行多账号测试（同时打开多个浏览器）"""
        print("🤖 开始多账号并行测试")
        print("=" * 60)
        print("⚠️  注意：将同时打开5个浏览器窗口，请确保内存足够")
        
        confirmation = input("确认开始并行测试？(y/n): ")
        if confirmation.lower() != 'y':
            print("❌ 测试取消")
            return
        
        threads = []
        for account in self.accounts:
            thread = threading.Thread(target=self.run_single_account_test, args=(account,))
            threads.append(thread)
            thread.start()
            time.sleep(5)  # 启动间隔
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        self.print_summary()
    
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "=" * 60)
        print("📊 多账号测试总结")
        print("=" * 60)
        
        successful = sum(1 for result in self.results.values() if result == "success")
        total = len(self.results)
        
        print(f"总账号数: {total}")
        print(f"成功账号: {successful}")
        print(f"失败账号: {total - successful}")
        print(f"成功率: {successful/total*100:.1f}%")
        
        print("\n详细结果:")
        for account, result in self.results.items():
            status_icon = "✅" if result == "success" else "❌"
            print(f"  {status_icon} {account}: {result}")
        
        # 保存结果
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"multi_browser_test_results_{timestamp}.json"
        
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': timestamp,
                'results': self.results,
                'summary': {
                    'total': total,
                    'successful': successful,
                    'success_rate': successful/total if total > 0 else 0
                }
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n📄 结果已保存: {result_file}")

def main():
    """主函数"""
    tester = MultiBrowserTester()
    
    print("🤖 小红书多账号测试系统")
    print("=" * 60)
    print("1. 顺序测试（逐个账号测试）")
    print("2. 并行测试（同时测试多个账号）")
    print("3. 单账号测试")
    print("0. 退出")
    print("=" * 60)
    
    while True:
        choice = input("请选择测试模式 (0-3): ").strip()
        
        if choice == '0':
            print("👋 退出程序")
            break
        elif choice == '1':
            tester.run_sequential_test()
            break
        elif choice == '2':
            tester.run_parallel_test()
            break
        elif choice == '3':
            print("可用账号:")
            for i, account in enumerate(tester.accounts):
                print(f"  {i}: {account['name']} - {', '.join(account['keywords'])}")
            
            try:
                account_idx = int(input("选择账号索引: "))
                if 0 <= account_idx < len(tester.accounts):
                    tester.run_single_account_test(tester.accounts[account_idx])
                else:
                    print("❌ 无效的账号索引")
            except ValueError:
                print("❌ 请输入有效数字")
            break
        else:
            print("❌ 无效选择，请重新输入")

if __name__ == "__main__":
    main()