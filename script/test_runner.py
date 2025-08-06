#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书自动化测试运行器
集成比特指纹浏览器，运行完整的测试流程
"""

import os
import sys
import json
import time
import logging
from datetime import datetime
from test_config import create_test_configs, TEST_ACCOUNTS, BIT_BROWSER_PROFILES, TEST_KEYWORDS
from bit_browser_integration import BitBrowserManager
from enhanced_xhs_automator import EnhancedXHSAutomator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(f'xhs_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class XHSTestRunner:
    """小红书自动化测试运行器"""
    
    def __init__(self, bit_api_url: str = "http://127.0.0.1:54345", bit_token: str = ""):
        """
        初始化测试运行器
        
        Args:
            bit_api_url: 比特指纹浏览器API地址
            bit_token: 比特指纹浏览器API token
        """
        self.bit_manager = BitBrowserManager(bit_api_url, bit_token)
        self.automator = EnhancedXHSAutomator(self.bit_manager)
        self.profile_mapping = {}
        self.test_results = {}
        
        logger.info("小红书自动化测试运行器已初始化")
    
    def setup_test_environment(self) -> bool:
        """设置测试环境"""
        try:
            logger.info("开始设置测试环境...")
            
            # 1. 创建测试配置文件
            logger.info("创建测试配置文件...")
            create_test_configs()
            
            # 2. 设置比特指纹浏览器配置文件
            logger.info("设置比特指纹浏览器配置文件...")
            self.profile_mapping = self.bit_manager.setup_test_profiles(BIT_BROWSER_PROFILES)
            
            if not self.profile_mapping:
                logger.error("比特指纹浏览器配置文件设置失败")
                return False
            
            logger.info(f"成功设置 {len(self.profile_mapping)} 个配置文件")
            
            # 3. 验证配置文件
            self._verify_profiles()
            
            logger.info("测试环境设置完成 ✅")
            return True
            
        except Exception as e:
            logger.error(f"测试环境设置失败: {str(e)}")
            return False
    
    def run_full_test(self, test_keywords: list = None) -> dict:
        """
        运行完整测试
        
        Args:
            test_keywords: 测试关键词列表，默认使用配置的关键词
            
        Returns:
            测试结果字典
        """
        if not self.profile_mapping:
            logger.error("请先设置测试环境")
            return {}
        
        test_keywords = test_keywords or TEST_KEYWORDS[:10]  # 默认使用前10个关键词
        
        logger.info("🚀 开始运行完整测试")
        logger.info(f"📋 测试配置:")
        logger.info(f"   - 账号数量: {len(self.profile_mapping)}")
        logger.info(f"   - 关键词数量: {len(test_keywords)}")
        logger.info(f"   - 测试关键词: {', '.join(test_keywords[:5])}{'...' if len(test_keywords) > 5 else ''}")
        
        try:
            # 运行自动化测试
            start_time = time.time()
            self.test_results = self.automator.run_test_session(self.profile_mapping, test_keywords)
            end_time = time.time()
            
            # 添加测试元信息
            self.test_results['_meta'] = {
                'start_time': start_time,
                'end_time': end_time,
                'duration': end_time - start_time,
                'test_keywords': test_keywords,
                'total_accounts': len(self.profile_mapping)
            }
            
            # 保存测试结果
            self._save_test_results()
            
            logger.info(f"🎉 完整测试运行完成，耗时: {end_time - start_time:.1f} 秒")
            return self.test_results
            
        except Exception as e:
            logger.error(f"完整测试运行失败: {str(e)}")
            return {}
    
    def run_single_account_test(self, account_index: int = 0, test_keywords: list = None) -> dict:
        """
        运行单个账号测试
        
        Args:
            account_index: 账号索引 (0-4)
            test_keywords: 测试关键词
            
        Returns:
            测试结果
        """
        if not self.profile_mapping:
            logger.error("请先设置测试环境")
            return {}
        
        if account_index >= len(self.profile_mapping):
            logger.error(f"账号索引超出范围: {account_index}")
            return {}
        
        local_profile_id = list(self.profile_mapping.keys())[account_index]
        test_keywords = test_keywords or TEST_KEYWORDS[:3]
        
        logger.info(f"🔍 开始单账号测试: {local_profile_id}")
        
        try:
            # 创建单账号配置映射
            single_mapping = {local_profile_id: self.profile_mapping[local_profile_id]}
            
            # 运行测试
            result = self.automator.run_test_session(single_mapping, test_keywords)
            
            logger.info(f"✅ 单账号测试完成: {local_profile_id}")
            return result
            
        except Exception as e:
            logger.error(f"单账号测试失败: {str(e)}")
            return {}
    
    def run_keyword_test(self, keywords: list) -> dict:
        """
        运行关键词测试
        
        Args:
            keywords: 要测试的关键词列表
            
        Returns:
            测试结果
        """
        if not self.profile_mapping:
            logger.error("请先设置测试环境")
            return {}
        
        logger.info(f"🎯 开始关键词测试: {', '.join(keywords)}")
        
        try:
            # 使用前2个账号进行关键词测试
            test_mapping = {}
            for i, (local_id, bit_id) in enumerate(self.profile_mapping.items()):
                if i < 2:  # 只使用前2个账号
                    test_mapping[local_id] = bit_id
            
            result = self.automator.run_test_session(test_mapping, keywords)
            
            logger.info(f"✅ 关键词测试完成")
            return result
            
        except Exception as e:
            logger.error(f"关键词测试失败: {str(e)}")
            return {}
    
    def cleanup_test_environment(self):
        """清理测试环境"""
        try:
            logger.info("开始清理测试环境...")
            
            if self.profile_mapping:
                self.bit_manager.cleanup_test_profiles(self.profile_mapping)
                self.profile_mapping.clear()
            
            logger.info("测试环境清理完成 ✅")
            
        except Exception as e:
            logger.error(f"测试环境清理失败: {str(e)}")
    
    def _verify_profiles(self):
        """验证配置文件"""
        logger.info("验证比特指纹浏览器配置文件...")
        
        # 获取配置文件列表
        profiles = self.bit_manager.api.get_profile_list()
        
        created_profiles = []
        for profile in profiles:
            if profile.get('name', '').startswith('XHS_Test_'):
                created_profiles.append(profile['name'])
        
        logger.info(f"发现测试配置文件: {len(created_profiles)} 个")
        for name in created_profiles:
            logger.info(f"  - {name}")
    
    def _save_test_results(self):
        """保存测试结果"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_results_{timestamp}.json"
            
            os.makedirs('test_results', exist_ok=True)
            filepath = os.path.join('test_results', filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.test_results, f, ensure_ascii=False, indent=2)
            
            logger.info(f"测试结果已保存: {filepath}")
            
        except Exception as e:
            logger.error(f"保存测试结果失败: {str(e)}")
    
    def get_test_statistics(self) -> dict:
        """获取测试统计信息"""
        if not self.test_results:
            return {}
        
        stats = {
            'accounts_tested': 0,
            'successful_accounts': 0,
            'failed_accounts': 0,
            'total_interactions': {
                'likes': 0,
                'comments': 0,
                'follows': 0,
                'keyword_matches': 0
            },
            'keywords_tested': set(),
            'success_rate': 0.0
        }
        
        for profile_id, result in self.test_results.items():
            if profile_id.startswith('_'):  # 跳过元数据
                continue
                
            stats['accounts_tested'] += 1
            
            if result.get('status') == 'success':
                stats['successful_accounts'] += 1
            else:
                stats['failed_accounts'] += 1
            
            # 统计互动数据
            interactions = result.get('interactions', {})
            for key in stats['total_interactions']:
                stats['total_interactions'][key] += interactions.get(key, 0)
            
            # 统计测试关键词
            keywords = result.get('keywords_tested', [])
            stats['keywords_tested'].update(keywords)
        
        # 计算成功率
        if stats['accounts_tested'] > 0:
            stats['success_rate'] = stats['successful_accounts'] / stats['accounts_tested']
        
        stats['keywords_tested'] = list(stats['keywords_tested'])
        
        return stats

def print_menu():
    """打印菜单"""
    print("\n" + "="*50)
    print("🤖 小红书自动化测试系统")
    print("="*50)
    print("1. 设置测试环境")
    print("2. 运行完整测试 (所有账号)")
    print("3. 运行单账号测试")
    print("4. 运行关键词测试")
    print("5. 查看测试统计")
    print("6. 清理测试环境")
    print("0. 退出")
    print("="*50)

def main():
    """主函数"""
    # 初始化测试运行器
    runner = XHSTestRunner()
    
    try:
        while True:
            print_menu()
            choice = input("请选择操作 (0-6): ").strip()
            
            if choice == '0':
                print("👋 退出系统")
                break
            
            elif choice == '1':
                print("\n🔧 设置测试环境...")
                success = runner.setup_test_environment()
                if success:
                    print("✅ 测试环境设置成功")
                else:
                    print("❌ 测试环境设置失败")
            
            elif choice == '2':
                print("\n🚀 运行完整测试...")
                if not runner.profile_mapping:
                    print("❌ 请先设置测试环境")
                    continue
                
                # 选择测试关键词
                print(f"可用关键词: {', '.join(TEST_KEYWORDS[:10])}")
                keyword_input = input("请输入要测试的关键词（逗号分隔，回车使用默认）: ").strip()
                
                if keyword_input:
                    test_keywords = [k.strip() for k in keyword_input.split(',')]
                else:
                    test_keywords = TEST_KEYWORDS[:5]  # 默认使用前5个
                
                results = runner.run_full_test(test_keywords)
                if results:
                    print("✅ 完整测试完成")
                else:
                    print("❌ 完整测试失败")
            
            elif choice == '3':
                print("\n🔍 运行单账号测试...")
                if not runner.profile_mapping:
                    print("❌ 请先设置测试环境")
                    continue
                
                # 显示可用账号
                profiles = list(runner.profile_mapping.keys())
                print("可用账号:")
                for i, profile in enumerate(profiles):
                    print(f"  {i}: {profile}")
                
                try:
                    account_index = int(input("请选择账号索引: "))
                    if 0 <= account_index < len(profiles):
                        result = runner.run_single_account_test(account_index)
                        if result:
                            print("✅ 单账号测试完成")
                        else:
                            print("❌ 单账号测试失败")
                    else:
                        print("❌ 无效的账号索引")
                except ValueError:
                    print("❌ 请输入有效的数字")
            
            elif choice == '4':
                print("\n🎯 运行关键词测试...")
                if not runner.profile_mapping:
                    print("❌ 请先设置测试环境")
                    continue
                
                print(f"可用关键词: {', '.join(TEST_KEYWORDS[:10])}")
                keyword_input = input("请输入要测试的关键词（逗号分隔）: ").strip()
                
                if keyword_input:
                    keywords = [k.strip() for k in keyword_input.split(',')]
                    result = runner.run_keyword_test(keywords)
                    if result:
                        print("✅ 关键词测试完成")
                    else:
                        print("❌ 关键词测试失败")
                else:
                    print("❌ 请输入关键词")
            
            elif choice == '5':
                print("\n📊 测试统计信息...")
                stats = runner.get_test_statistics()
                if stats:
                    print(f"测试账号数: {stats['accounts_tested']}")
                    print(f"成功账号数: {stats['successful_accounts']}")
                    print(f"失败账号数: {stats['failed_accounts']}")
                    print(f"成功率: {stats['success_rate']*100:.1f}%")
                    print(f"总点赞数: {stats['total_interactions']['likes']}")
                    print(f"总评论数: {stats['total_interactions']['comments']}")
                    print(f"总关注数: {stats['total_interactions']['follows']}")
                    print(f"关键词匹配数: {stats['total_interactions']['keyword_matches']}")
                    print(f"测试关键词: {', '.join(stats['keywords_tested'])}")
                else:
                    print("❌ 暂无测试数据")
            
            elif choice == '6':
                print("\n🧹 清理测试环境...")
                runner.cleanup_test_environment()
                print("✅ 测试环境清理完成")
            
            else:
                print("❌ 无效选择，请重新输入")
            
            input("\n按回车键继续...")
    
    except KeyboardInterrupt:
        print("\n\n👋 用户中断，正在清理...")
    
    except Exception as e:
        logger.error(f"系统异常: {str(e)}")
        print(f"❌ 系统异常: {str(e)}")
    
    finally:
        # 确保清理测试环境
        try:
            runner.cleanup_test_environment()
        except:
            pass
        print("🎉 系统已安全退出")

if __name__ == "__main__":
    main()