#!/usr/bin/env python3
"""
下载匹配BitBrowser Chrome版本的ChromeDriver
"""

import requests
import zipfile
import os
import sys

def download_chromedriver():
    """下载ChromeDriver 134版本"""
    url = "https://storage.googleapis.com/chrome-for-testing-public/134.0.6998.69/win64/chromedriver-win64.zip"
    
    print("🔽 正在下载ChromeDriver 134...")
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # 保存zip文件
        zip_path = "chromedriver-134.zip"
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("✅ 下载完成，正在解压...")
        
        # 解压文件
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        
        # 移动chromedriver.exe到当前目录
        driver_path = os.path.join("chromedriver-win64", "chromedriver.exe")
        if os.path.exists(driver_path):
            if os.path.exists("chromedriver.exe"):
                os.remove("chromedriver.exe")
            
            os.rename(driver_path, "chromedriver.exe")
            print("✅ ChromeDriver 134 安装完成")
            
            # 清理文件
            os.remove(zip_path)
            if os.path.exists("chromedriver-win64"):
                import shutil
                shutil.rmtree("chromedriver-win64")
            
            return True
        else:
            print("❌ 解压失败，找不到chromedriver.exe")
            return False
            
    except Exception as e:
        print(f"❌ 下载失败: {str(e)}")
        return False

if __name__ == "__main__":
    if download_chromedriver():
        print("🎉 ChromeDriver 134 安装成功！")
    else:
        print("❌ ChromeDriver 134 安装失败！")
        sys.exit(1)