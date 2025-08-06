#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
比特指纹浏览器集成模块
提供比特指纹浏览器API对接功能
"""

import requests
import json
import time
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)

class BitBrowserAPI:
    """比特指纹浏览器API接口"""
    
    def __init__(self, api_url: str = "http://127.0.0.1:54345", token: str = ""):
        """
        初始化比特指纹浏览器API
        
        Args:
            api_url: API地址，默认本地地址
            token: API访问令牌
        """
        self.api_url = api_url.rstrip('/')
        self.token = token
        self.session = requests.Session()
        
        # 设置请求头
        if token:
            self.session.headers.update({
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            })
    
    def get_profile_list(self) -> List[Dict]:
        """获取配置文件列表"""
        try:
            response = self.session.get(f"{self.api_url}/browser/list")
            if response.status_code == 200:
                data = response.json()
                return data.get('data', [])
            else:
                logger.error(f"获取配置文件列表失败: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"获取配置文件列表异常: {str(e)}")
            return []
    
    def create_profile(self, profile_config: Dict) -> Optional[str]:
        """
        创建浏览器配置文件
        
        Args:
            profile_config: 配置文件参数
            
        Returns:
            配置文件ID，失败返回None
        """
        try:
            response = self.session.post(
                f"{self.api_url}/browser/create",
                json=profile_config
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    profile_id = data.get('data', {}).get('id')
                    logger.info(f"创建配置文件成功: {profile_id}")
                    return profile_id
                else:
                    logger.error(f"创建配置文件失败: {data.get('msg')}")
                    return None
            else:
                logger.error(f"创建配置文件请求失败: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"创建配置文件异常: {str(e)}")
            return None
    
    def open_browser(self, profile_id: str, load_extensions: bool = True) -> Optional[Dict]:
        """
        打开浏览器
        
        Args:
            profile_id: 配置文件ID
            load_extensions: 是否加载扩展
            
        Returns:
            浏览器信息，包含调试端口等
        """
        try:
            params = {
                'id': profile_id,
                'load_extensions': load_extensions
            }
            
            response = self.session.get(
                f"{self.api_url}/browser/open",
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    browser_info = data.get('data')
                    logger.info(f"打开浏览器成功: {profile_id}, 调试端口: {browser_info.get('debug_port')}")
                    return browser_info
                else:
                    logger.error(f"打开浏览器失败: {data.get('msg')}")
                    return None
            else:
                logger.error(f"打开浏览器请求失败: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"打开浏览器异常: {str(e)}")
            return None
    
    def close_browser(self, profile_id: str) -> bool:
        """
        关闭浏览器
        
        Args:
            profile_id: 配置文件ID
            
        Returns:
            是否成功关闭
        """
        try:
            params = {'id': profile_id}
            response = self.session.get(
                f"{self.api_url}/browser/close",
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    logger.info(f"关闭浏览器成功: {profile_id}")
                    return True
                else:
                    logger.error(f"关闭浏览器失败: {data.get('msg')}")
                    return False
            else:
                logger.error(f"关闭浏览器请求失败: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"关闭浏览器异常: {str(e)}")
            return False
    
    def delete_profile(self, profile_id: str) -> bool:
        """
        删除配置文件
        
        Args:
            profile_id: 配置文件ID
            
        Returns:
            是否成功删除
        """
        try:
            params = {'id': profile_id}
            response = self.session.get(
                f"{self.api_url}/browser/delete",
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    logger.info(f"删除配置文件成功: {profile_id}")
                    return True
                else:
                    logger.error(f"删除配置文件失败: {data.get('msg')}")
                    return False
            else:
                logger.error(f"删除配置文件请求失败: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"删除配置文件异常: {str(e)}")
            return False

class BitBrowserManager:
    """比特指纹浏览器管理器"""
    
    def __init__(self, api_url: str = "http://127.0.0.1:54345", token: str = ""):
        """
        初始化比特指纹浏览器管理器
        
        Args:
            api_url: API地址
            token: API访问令牌
        """
        self.api = BitBrowserAPI(api_url, token)
        self.active_browsers = {}  # 记录活跃的浏览器
        
    def setup_test_profiles(self, bit_profiles_config: List[Dict]) -> Dict[str, str]:
        """
        设置测试配置文件
        
        Args:
            bit_profiles_config: 比特指纹浏览器配置列表
            
        Returns:
            配置文件ID映射字典 {local_profile_id: bit_profile_id}
        """
        profile_mapping = {}
        
        for config in bit_profiles_config:
            local_id = config['profile_id']
            
            # 构建比特指纹浏览器配置
            bit_config = self._build_bit_profile_config(config)
            
            # 创建配置文件
            bit_profile_id = self.api.create_profile(bit_config)
            
            if bit_profile_id:
                profile_mapping[local_id] = bit_profile_id
                logger.info(f"配置文件映射创建成功: {local_id} -> {bit_profile_id}")
            else:
                logger.error(f"配置文件创建失败: {local_id}")
        
        return profile_mapping
    
    def _build_bit_profile_config(self, config: Dict) -> Dict:
        """
        构建比特指纹浏览器配置参数
        
        Args:
            config: 本地配置
            
        Returns:
            比特指纹浏览器API配置
        """
        fingerprint = config['fingerprint']
        proxy = config.get('proxy', {})
        
        bit_config = {
            "name": f"XHS_Test_{config['profile_id']}",
            "domain_name": "www.xiaohongshu.com",
            "open_urls": ["https://www.xiaohongshu.com"],
            "repeat_config": [],
            
            # 操作系统配置
            "os": fingerprint['os'],
            
            # 用户代理
            "user_agent": fingerprint['ua'],
            
            # 分辨率
            "resolution": fingerprint['resolution'],
            
            # 时区
            "timezone": fingerprint['timezone'],
            
            # 语言
            "language": fingerprint.get('language', 'zh-CN,zh;q=0.9'),
            
            # WebGL配置
            "webgl_vendor": fingerprint.get('webgl_vendor', ''),
            "webgl_renderer": fingerprint.get('webgl_renderer', ''),
            
            # Canvas指纹
            "canvas": fingerprint.get('canvas_fingerprint', 'random'),
            
            # 代理配置
            "proxy_method": 2 if proxy else 1,  # 1=无代理，2=HTTP代理
            "proxy_type": proxy.get('type', 'http'),
            "proxy_host": proxy.get('host', ''),
            "proxy_port": proxy.get('port', ''),
            "proxy_user": proxy.get('username', ''),
            "proxy_password": proxy.get('password', ''),
            
            # 其他配置
            "font": [],
            "canvas_switch": 1,
            "webgl_switch": 1,
            "audio_switch": 1,
            "timezone_switch": 1,
            "location_switch": 0,
            "cpu_switch": 1,
            "memory_switch": 1,
            "do_not_track": 0,
            "port_scan_switch": 1,
            "media_devices_switch": 1
        }
        
        return bit_config
    
    def start_browser_session(self, profile_mapping: Dict, local_profile_id: str) -> Optional[Dict]:
        """
        启动浏览器会话
        
        Args:
            profile_mapping: 配置文件映射
            local_profile_id: 本地配置文件ID
            
        Returns:
            浏览器会话信息
        """
        bit_profile_id = profile_mapping.get(local_profile_id)
        if not bit_profile_id:
            logger.error(f"未找到配置文件映射: {local_profile_id}")
            return None
        
        # 打开浏览器
        browser_info = self.api.open_browser(bit_profile_id)
        if browser_info:
            self.active_browsers[local_profile_id] = {
                'bit_profile_id': bit_profile_id,
                'debug_port': browser_info.get('debug_port'),
                'ws_url': browser_info.get('ws', {}).get('selenium'),
                'start_time': time.time()
            }
            return browser_info
        
        return None
    
    def stop_browser_session(self, local_profile_id: str) -> bool:
        """
        停止浏览器会话
        
        Args:
            local_profile_id: 本地配置文件ID
            
        Returns:
            是否成功停止
        """
        if local_profile_id not in self.active_browsers:
            logger.warning(f"浏览器会话不存在: {local_profile_id}")
            return False
        
        browser_info = self.active_browsers[local_profile_id]
        bit_profile_id = browser_info['bit_profile_id']
        
        # 关闭浏览器
        success = self.api.close_browser(bit_profile_id)
        if success:
            del self.active_browsers[local_profile_id]
            logger.info(f"浏览器会话已停止: {local_profile_id}")
        
        return success
    
    def cleanup_test_profiles(self, profile_mapping: Dict) -> None:
        """
        清理测试配置文件
        
        Args:
            profile_mapping: 配置文件映射
        """
        for local_id, bit_id in profile_mapping.items():
            # 确保浏览器已关闭
            self.api.close_browser(bit_id)
            
            # 删除配置文件
            self.api.delete_profile(bit_id)
            
            logger.info(f"已清理测试配置文件: {local_id} -> {bit_id}")
    
    def get_active_sessions(self) -> Dict:
        """获取活跃会话信息"""
        return self.active_browsers.copy()

# 辅助函数
def create_bit_browser_options(debug_port: int) -> dict:
    """
    创建连接比特指纹浏览器的Selenium选项
    
    Args:
        debug_port: 调试端口
        
    Returns:
        Chrome选项字典
    """
    from selenium import webdriver
    
    options = webdriver.ChromeOptions()
    options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    return options

def wait_for_browser_ready(debug_port: int, timeout: int = 30) -> bool:
    """
    等待浏览器就绪
    
    Args:
        debug_port: 调试端口
        timeout: 超时时间（秒）
        
    Returns:
        是否就绪
    """
    import socket
    import time
    
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', debug_port))
            sock.close()
            
            if result == 0:
                logger.info(f"浏览器调试端口 {debug_port} 已就绪")
                return True
                
        except Exception as e:
            logger.debug(f"等待浏览器就绪检查异常: {str(e)}")
        
        time.sleep(1)
    
    logger.error(f"等待浏览器就绪超时: {debug_port}")
    return False