#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器调试工具
专门用于诊断和解决比特指纹浏览器API连接问题
"""

import requests
import json
import time
import socket
import subprocess
import os

class BitBrowserDebugger:
    """比特指纹浏览器调试器"""
    
    def __init__(self):
        self.common_ports = [54345, 50325, 35555, 35556, 54346, 54344]
        self.common_paths = [
            "/browser/list",
            "/api/browser/list", 
            "/browser",
            "/api/status",
            "/status",
            "/health",
            "/ping",
            "/api/ping"
        ]
    
    def check_port_open(self, port, host="127.0.0.1"):
        """检查端口是否开放"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def scan_all_ports(self):
        """扫描所有可能的端口"""
        print("🔍 扫描比特指纹浏览器可能的API端口...")
        
        open_ports = []
        for port in self.common_ports:
            if self.check_port_open(port):
                open_ports.append(port)
                print(f"✅ 端口 {port} 开放")
            else:
                print(f"❌ 端口 {port} 关闭")
        
        return open_ports
    
    def test_api_endpoints(self, port):
        """测试API端点"""
        print(f"\n🧪 测试端口 {port} 的API端点...")
        
        base_url = f"http://127.0.0.1:{port}"
        working_endpoints = []
        
        for path in self.common_paths:
            try:
                url = f"{base_url}{path}"
                print(f"  测试: {url}")
                
                response = requests.get(url, timeout=5)
                print(f"    状态码: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"    ✅ 成功！")
                    try:
                        data = response.json()
                        print(f"    返回数据: {json.dumps(data, indent=2, ensure_ascii=False)[:200]}...")
                    except:
                        print(f"    返回内容: {response.text[:100]}...")
                    working_endpoints.append(path)
                elif response.status_code == 401:
                    print(f"    🔑 需要认证 (401)")
                elif response.status_code == 403:
                    print(f"    🚫 权限不足 (403)")
                elif response.status_code == 404:
                    print(f"    ❌ 端点不存在 (404)")
                else:
                    print(f"    ⚠️  其他状态码: {response.status_code}")
                    
                time.sleep(0.5)
                
            except requests.exceptions.ConnectionError:
                print(f"    ❌ 连接失败")
            except requests.exceptions.Timeout:
                print(f"    ❌ 超时")
            except Exception as e:
                print(f"    ❌ 异常: {str(e)}")
        
        return working_endpoints
    
    def check_bitbrowser_process(self):
        """检查比特指纹浏览器进程"""
        print("🔍 检查比特指纹浏览器进程...")
        
        try:
            # Windows系统检查进程
            result = subprocess.run(['tasklist'], capture_output=True, text=True)
            output = result.stdout.lower()
            
            bitbrowser_processes = []
            lines = output.split('\n')
            for line in lines:
                if any(keyword in line for keyword in ['bitbrowser', 'bit_browser', 'chrome', 'browser']):
                    if 'bitbrowser' in line or 'bit' in line:
                        bitbrowser_processes.append(line.strip())
            
            if bitbrowser_processes:
                print("✅ 找到可能的比特指纹浏览器进程:")
                for process in bitbrowser_processes:
                    print(f"  {process}")
            else:
                print("❌ 未找到比特指纹浏览器进程")
                print("💡 请确认比特指纹浏览器是否正在运行")
            
            return len(bitbrowser_processes) > 0
            
        except Exception as e:
            print(f"❌ 检查进程失败: {str(e)}")
            return False
    
    def test_different_auth_methods(self, port):
        """测试不同的认证方法"""
        print(f"\n🔐 测试端口 {port} 的不同认证方法...")
        
        base_url = f"http://127.0.0.1:{port}"
        test_endpoint = "/browser/list"
        
        # 方法1: 无认证
        try:
            response = requests.get(f"{base_url}{test_endpoint}")
            print(f"无认证: 状态码 {response.status_code}")
        except Exception as e:
            print(f"无认证: 失败 - {str(e)}")
        
        # 方法2: 基本认证
        auth_combinations = [
            ("admin", "admin"),
            ("bitbrowser", "bitbrowser"),
            ("api", "api"),
            ("", "")
        ]
        
        for username, password in auth_combinations:
            try:
                response = requests.get(
                    f"{base_url}{test_endpoint}",
                    auth=(username, password)
                )
                print(f"基本认证 ({username}:{password}): 状态码 {response.status_code}")
                if response.status_code == 200:
                    print(f"  ✅ 认证成功！")
                    return username, password
            except Exception as e:
                print(f"基本认证 ({username}:{password}): 失败 - {str(e)}")
        
        # 方法3: Token认证
        test_tokens = [
            "test",
            "bitbrowser",
            "api_key",
            "token"
        ]
        
        for token in test_tokens:
            try:
                headers = {"Authorization": f"Bearer {token}"}
                response = requests.get(f"{base_url}{test_endpoint}", headers=headers)
                print(f"Token认证 ({token}): 状态码 {response.status_code}")
                if response.status_code == 200:
                    print(f"  ✅ Token认证成功！")
                    return "token", token
            except Exception as e:
                print(f"Token认证 ({token}): 失败 - {str(e)}")
        
        return None, None
    
    def comprehensive_test(self):
        """综合测试"""
        print("🔧 比特指纹浏览器API综合诊断")
        print("=" * 60)
        
        # 1. 检查进程
        process_running = self.check_bitbrowser_process()
        
        # 2. 扫描端口
        open_ports = self.scan_all_ports()
        
        if not open_ports:
            print("\n❌ 未找到开放的API端口")
            print("💡 建议:")
            print("  1. 确认比特指纹浏览器正在运行")
            print("  2. 检查API服务是否启用")
            print("  3. 查看比特指纹浏览器设置中的API配置")
            return None
        
        # 3. 测试API端点
        working_config = None
        for port in open_ports:
            endpoints = self.test_api_endpoints(port)
            if endpoints:
                print(f"\n✅ 端口 {port} 有可用的API端点: {endpoints}")
                
                # 4. 测试认证方法
                auth_user, auth_pass = self.test_different_auth_methods(port)
                
                working_config = {
                    "api_url": f"http://127.0.0.1:{port}",
                    "working_endpoints": endpoints,
                    "auth_user": auth_user,
                    "auth_pass": auth_pass
                }
                break
        
        if working_config:
            print(f"\n🎉 找到可用的API配置:")
            print(f"  API地址: {working_config['api_url']}")
            print(f"  可用端点: {working_config['working_endpoints']}")
            if working_config['auth_user']:
                print(f"  认证信息: {working_config['auth_user']}:{working_config['auth_pass']}")
            
            # 保存配置
            with open('bitbrowser_api_config.json', 'w') as f:
                json.dump(working_config, f, indent=2)
            print(f"  配置已保存到: bitbrowser_api_config.json")
        
        return working_config

def main():
    """主函数"""
    debugger = BitBrowserDebugger()
    
    print("🤖 比特指纹浏览器API调试工具")
    print("=" * 60)
    print("1. 综合诊断")
    print("2. 扫描端口")
    print("3. 测试指定端口")
    print("4. 检查进程")
    print("0. 退出")
    print("=" * 60)
    
    choice = input("请选择操作 (0-4): ").strip()
    
    if choice == '1':
        debugger.comprehensive_test()
    elif choice == '2':
        debugger.scan_all_ports()
    elif choice == '3':
        port = input("请输入端口号 (默认54345): ").strip()
        port = int(port) if port else 54345
        debugger.test_api_endpoints(port)
    elif choice == '4':
        debugger.check_bitbrowser_process()
    elif choice == '0':
        print("👋 退出")
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()