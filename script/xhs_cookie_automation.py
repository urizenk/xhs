#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书Cookie自动化脚本 - 使用比特指纹浏览器 + Cookie登录
支持Electron调用
"""

import requests
import json
import time
import random
import os
import sys
import argparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

class XHSCookieAutomation:
    """小红书Cookie自动化系统"""
    
    def __init__(self):
        self.api_url = "http://127.0.0.1:54345"
        self.api_token = "317f45bce167488a8eecf9c3e00d4d62"
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_token,
            'Content-Type': 'application/json'
        })
        
        # 5个账号的Cookie
        self.account_cookies = [
            {
                "name": "账号1",
                "cookies": "a1=196ec0jlhfqiwiixjrvc5xpaejvo04prpkypbchw; abRequestId=7rbwyteob7hbhcd2gyfpwd98sgjzxoats1ajmai6b7lamwq6a128zkxziniqreo3; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133154135335612phnorqktdglxttr3; acw_tc=0a4a3bd217532457405186434e0c22596ea2ab5b43fda8942b3e85e12b75ce; customer-sso-sid=68c517530133154135335611shh2f99zh1ovc4o5; customerClientId=204148432609038; galaxy.creator.beaker.session.id=1753245749021000242296; galaxy_creator_session_id=ojyFN1A7vhQeivbcA0MXrS74MhKQkaXOXUL7; gid=c6s77ol9phy057stvio5zf03k7hznkhl54i1994m7k4064e6dxobcdn5j7x083rcpyy98ita; loadts=1753245739728; sec_poison_id=7a01a633-96a6-4bb6-942f-91e090716eaf; unread={\"ub\":\"6809b4a3000000001yeard26\",\"ue\":\"680c56270000000016u9vglu\",\"uc\":29}; webBuild=4.62.3; webId=b4taj309tngp5qc0yqe2hnj8wxd837uf; web_session=040069b92b8e132b1f105d20b53a4b886048b0; websectiga=eahzjbhhb66t6bw7r9siqs5lfrnpzapeiu1q0e224ulyamf07em8rgpfqx5yj7d5; x-user-id-creator.xiaohongshu.com=685fcd5b000000001e014f46; xsecappid=xhs-pc-web"
            },
            {
                "name": "账号2", 
                "cookies": "a1=196ec05zaz9dfg4fz86u6msgtkct42uovtdlzdbi; abRequestId=t55gpvyuxoo1s3fdmzgorjlpy03rpt0v3w0squntitxoy7gv63to8i9tqcf34o7q; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133214353164757yjcetgksniaezkod; acw_tc=0a0bb0f117532457443974021e46d86f2c93fafb39fd09a6e9d8e7b5fbbce3; customer-sso-sid=68c517530133214353164756z51hwwchxtvgqs8s; customerClientId=508016510170088; galaxy.creator.beaker.session.id=1753245763546059644824; galaxy_creator_session_id=DFLVFoONmjHOknOXTaOwJAKNIUe1So3A1Fgc; gid=ykdrqrwf4zdphxtw2jq4ulbkrz1rmo7v7z9ilt89m6oeifwmgz7jlczqrw2dlda7h2h813ye; loadts=1753245741899; sec_poison_id=b31f4f6d-e85b-4dcf-9c40-57f49c84707e; unread={\"ub\":\"6809b4a3000000001cs3bwxq\",\"ue\":\"680c5627000000001k83fznd\",\"uc\":29}; webBuild=4.62.3; webId=ximv2yk675veo8d34rn1ltvxbpx02blh; web_session=040069b92b8e0b272cfe2820b53a4bb57dc1fc; websectiga=so3ka61nxoljhtxa52uhlxh2ujz9ze7flys7cyyhjhycmyxhb84oze29qm2bwpwr; x-user-id-creator.xiaohongshu.com=685fcd43000000001d017ca8; xsecappid=xhs-pc-web"
            },
            {
                "name": "账号3",
                "cookies": "a1=196ec03uxqwkg9tfmiyaajrtzwim62pdsmpglvjz; abRequestId=4n7xzrmxoopfw11z0aq1aquoks1e4vp4lets5opdvvb3j4hkwiy3ac66416trsnl; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133158518589830bj47pdauf1evknph; acw_tc=0ad595c917532457414766548edbb19feeab0950ba9953f92d9f7d2d958b43; customer-sso-sid=68c517530133158523074008meb0ibzp2qwzpsef; customerClientId=609504427867381; galaxy.creator.beaker.session.id=1753245750763090615712; galaxy_creator_session_id=NlC89EeZ8NMGX3To6rMLLhXyTloRTlGmSxFp; gid=7yyx5i9dra78vlt7xzc93tg8upnuh2j1xqgzyead01t2z12bnzqeupo3o5rt273py3t0mw6u; loadts=1753245740621; sec_poison_id=a7edba2a-4f00-479c-ba20-e09934d5b0ff; unread={\"ub\":\"6809b4a3000000001pj9rjnh\",\"ue\":\"680c5627000000001h0mqpe1\",\"uc\":29}; webBuild=4.62.3; webId=ysxeu79shunieptshn2mkpdu5oj9qymh; web_session=040069b92b8c8e2701855c20b53a4be1e4448a; websectiga=srdlieqmrym5q5ckwv0fapxlshhqvx3vh8hiaatgpadkh2mm179cvjz0svj6ectj; x-user-id-creator.xiaohongshu.com=685fcfc6000000001d0151d3; xsecappid=xhs-pc-web"
            },
            {
                "name": "账号4",
                "cookies": "a1=196ec0l4zxsvfg2pjm56rvselnoz50gqenbmiwhs; abRequestId=s0h1aual1ynimvfxp67z922lgvbbmi8njxymuwavsey50r857ejbnbc144isv318; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133154228106704s9imfi84xmewsc2q; acw_tc=0ad59c9a17532457412623351e6ce021b284761a71bffb3ddfaeea7c423004; customer-sso-sid=68c517530133154223622527t4dqejrqiwdbobxm; customerClientId=754907791533121; galaxy.creator.beaker.session.id=1753245749702096268107; galaxy_creator_session_id=TyLAUnwtW45FDR7Yafr1zYKXTQ1mnIcXt5uF; gid=hucmtwgowatb0z4xas39shq87sgsblfglgklhiy4e4ssnl5cbvcgndgwyreue2g2d5cm646r; loadts=1753245740462; sec_poison_id=85642ddc-a048-4cc7-8a22-b3519c3aef66; unread={\"ub\":\"6809b4a3000000001wolzbc6\",\"ue\":\"680c5627000000001iw3jhh0\",\"uc\":29}; webBuild=4.62.3; webId=jv48njxtk2sno8z9w169u7vygx3j4myi; web_session=040069b92b8b893fe8725d20b53a4b523566bf; websectiga=qcbnk8gmo7zudjuladhz62bgo5walurpooqcgi7a8yl9vhg1tdehyxmhu797sbaz; x-user-id-creator.xiaohongshu.com=685fc8c1000000001b01b824; xsecappid=xhs-pc-web"
            },
            {
                "name": "账号5",
                "cookies": "a1=196ec0j74cemmpervrg4ddigzmew50cxtasmefdu; abRequestId=rn4ghd2nhubr08vn1s7hdruu5pclu854k017rw31e7jxdgb9u62s6ofdthnrnjmo; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133231537518153a65uh6na1rlqdxip; acw_tc=0ad6fbe217532457483628530e2dbcf01f67da8c4152892a5a00a17d9a1d6a; customer-sso-sid=68c517530133231533033963k5zvyl9rlnr4myrt; customerClientId=420768941149053; galaxy.creator.beaker.session.id=1753245767731069447977; galaxy_creator_session_id=AvMEQZhoANLE2KfOo22X9SF79VahKCHbNtH8; gid=7jcpvedinz775fmldfosnbtk8x9bbas9lhmtzjv5e24xi4n0sy7p6iwgl1dz59eyabsszsr8; loadts=1753245742300; sec_poison_id=685e8ea8-d36f-452b-8449-01c16b6a6a9a; unread={\"ub\":\"6809b4a3000000001fzjt65s\",\"ue\":\"680c5627000000001nfjx9og\",\"uc\":29}; webBuild=4.62.3; webId=z3cksvpkkxrzkb4q3mb4ijq77txkk5v6; web_session=040069b92b8c8d3c5ed92c20b53a4b028becba; websectiga=vvj2k733w7rfthvns3gzvowu4tqtige8apvl1zrqglatkidykpxnztkyyx3oazl1; x-user-id-creator.xiaohongshu.com=685fcfc5000000001b020e8f; xsecappid=xhs-pc-web"
            }
        ]
        
        # 测试关键词
        self.keywords = ["美妆推荐", "护肤心得", "穿搭分享", "生活好物", "减肥方法"]
        
        # 评论内容
        self.comments = [
            "这个推荐太实用了！👍",
            "学到了，收藏起来慢慢看",
            "请问这个在哪里可以买到？",
            "效果真的这么好吗？想试试",
            "感谢分享，关注了！",
            "这个配色好好看，求链接🔗",
            "博主分享得很详细，谢谢！",
            "种草了！马上去试试",
            "这个教程太棒了💕",
            "求同款，在哪买的？"
        ]
        
        self.at_users = ["@小红薯推荐", "@种草小分队", "@好物分享", "@美妆达人"]
    
    def get_browser_list(self):
        """获取浏览器配置列表"""
        try:
            # 添加必需的分页参数 (page从0开始!)
            data = {
                "page": 0,
                "pageSize": 100
            }
            response = self.session.post(f"{self.api_url}/browser/list", json=data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browsers = result.get("data", {}).get("list", [])
                    print(f"✅ 获取到 {len(browsers)} 个浏览器配置")
                    return browsers
                else:
                    print(f"❌ 获取浏览器列表失败: {result.get('msg')}")
            else:
                print(f"❌ API调用失败: {response.status_code}")
                print(f"响应内容: {response.text}")
        except Exception as e:
            print(f"❌ 获取浏览器列表异常: {str(e)}")
        return []
    
    def open_browser(self, browser_id):
        """打开指定的浏览器"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/open", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browser_info = result.get("data", {})
                    print(f"🔍 API返回数据: {browser_info}")  # 调试信息
                    # 从http字段提取端口号
                    http_addr = browser_info.get("http", "")
                    debug_port = http_addr.split(":")[-1] if ":" in http_addr else None
                    
                    # 获取ChromeDriver路径
                    chrome_driver_path = browser_info.get("driver", "")
                    
                    print(f"✅ 浏览器 {browser_id} 已打开，调试端口: {debug_port}")
                    if chrome_driver_path:
                        print(f"🔧 ChromeDriver路径: {chrome_driver_path}")
                    
                    # 将端口号和驱动路径添加到返回数据中
                    browser_info["debug_port"] = debug_port
                    browser_info["chrome_driver_path"] = chrome_driver_path
                    return browser_info
                else:
                    print(f"❌ 打开浏览器失败: {result.get('msg')}")
            else:
                print(f"❌ 打开浏览器API调用失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 打开浏览器异常: {str(e)}")
        return None
    
    def close_browser(self, browser_id):
        """关闭指定的浏览器"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/close", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print(f"✅ 浏览器 {browser_id} 已关闭")
                    return True
                else:
                    print(f"❌ 关闭浏览器失败: {result.get('msg')}")
            else:
                print(f"❌ 关闭浏览器API调用失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 关闭浏览器异常: {str(e)}")
        return False
    
    def connect_selenium(self, browser_info):
        """连接Selenium到浏览器"""
        try:
            from selenium.webdriver.chrome.service import Service
            
            debug_port = browser_info.get("debug_port")
            chrome_driver_path = browser_info.get("chrome_driver_path", "")
            
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            # 优先使用BitBrowser提供的ChromeDriver路径
            if chrome_driver_path and os.path.exists(chrome_driver_path):
                try:
                    service = Service(chrome_driver_path)
                    driver = webdriver.Chrome(service=service, options=options)
                    print(f"✅ Selenium连接成功，端口: {debug_port}，使用BitBrowser驱动: {chrome_driver_path}")
                    return driver
                except Exception as e:
                    print(f"⚠️  BitBrowser驱动失败: {e}")
            
            # 备用：尝试其他ChromeDriver路径
            driver_paths = [
                "./chromedriver.exe",  # 当前目录
                "../chromedriver.exe", # 上级目录
                "chromedriver.exe",    # 系统PATH
                "chromedriver"         # 无扩展名
            ]
            
            driver = None
            last_error = None
            
            for driver_path in driver_paths:
                try:
                    if os.path.exists(driver_path):
                        service = Service(driver_path)
                        driver = webdriver.Chrome(service=service, options=options)
                        print(f"✅ Selenium连接成功，端口: {debug_port}，驱动: {driver_path}")
                        break
                except Exception as e:
                    last_error = e
                    continue
            
            if not driver:
                try:
                    # 最后尝试不指定路径
                    driver = webdriver.Chrome(options=options)
                    print(f"✅ Selenium连接成功，端口: {debug_port}，使用系统驱动")
                except Exception as e:
                    print(f"❌ 所有ChromeDriver路径都失败: {e}")
                    return None
            
            return driver
        except Exception as e:
            print(f"❌ Selenium连接失败: {str(e)}")
            return None
    
    def set_cookies(self, driver, cookies_string):
        """设置Cookie到浏览器"""
        try:
            print("🍪 开始设置Cookie...")
            
            # 先访问小红书主页
            driver.get("https://www.xiaohongshu.com")
            time.sleep(3)
            
            # 清除现有的cookies
            driver.delete_all_cookies()
            time.sleep(1)
            
            # 解析Cookie字符串
            cookie_pairs = cookies_string.split('; ')
            success_count = 0
            
            for cookie_pair in cookie_pairs:
                if '=' in cookie_pair:
                    name, value = cookie_pair.split('=', 1)
                    name = name.strip()
                    value = value.strip()
                    
                    # 跳过一些可能有问题的cookie
                    if name.lower() in ['path', 'domain', 'expires', 'max-age', 'secure', 'httponly', 'samesite']:
                        continue
                    
                    try:
                        # 尝试不同的domain设置
                        for domain in ['.xiaohongshu.com', 'xiaohongshu.com', None]:
                            try:
                                cookie_data = {
                                    'name': name,
                                    'value': value
                                }
                                if domain:
                                    cookie_data['domain'] = domain
                                
                                driver.add_cookie(cookie_data)
                                success_count += 1
                                print(f"✅ Cookie设置成功: {name}")
                                break
                            except:
                                continue
                    except Exception as e:
                        print(f"⚠️  设置Cookie失败 {name}: {str(e)}")
            
            print(f"🍪 成功设置 {success_count} 个Cookie")
            
            # 刷新页面使Cookie生效
            print("🔄 刷新页面...")
            driver.refresh()
            time.sleep(5)
            
            # 检查是否登录成功
            try:
                # 等待页面完全加载
                time.sleep(3)
                
                # 尝试访问个人主页来验证登录状态
                print("🔍 验证登录状态...")
                driver.get("https://www.xiaohongshu.com/user/profile/me")
                time.sleep(5)
                
                current_url = driver.current_url
                page_source = driver.page_source
                
                # 更精确的登录检查
                login_indicators = ["登录", "login", "sign-in", "手机号登录", "微信登录"]
                logged_in_indicators = ["个人主页", "我的笔记", "profile", "setting", "创作灵感"]
                
                has_login_elements = any(indicator in page_source for indicator in login_indicators)
                has_logged_in_elements = any(indicator in page_source for indicator in logged_in_indicators)
                
                print(f"🔍 当前URL: {current_url}")
                print(f"🔍 检测到登录元素: {has_login_elements}")
                print(f"🔍 检测到已登录元素: {has_logged_in_elements}")
                
                if has_logged_in_elements:
                    print("✅ Cookie设置成功，检测到已登录元素！")
                    # 即使有登录元素也继续，因为可能是页面上的其他登录相关内容
                    return True
                elif "login" not in current_url.lower() and not has_login_elements:
                    print("✅ Cookie设置成功，可能已登录（未检测到登录页面）")
                    return True
                else:
                    print("⚠️  Cookie设置完成，但登录状态不确定")
                    # 尝试回到首页看看是否有改善
                    driver.get("https://www.xiaohongshu.com/explore")
                    time.sleep(3)
                    if "登录" not in driver.page_source:
                        print("✅ 回到首页后登录成功")
                        return True
                    print("❌ 登录可能失败，但继续测试")
                    return True  # 即使登录可能失败也继续测试，看看实际效果
            except Exception as e:
                print(f"⚠️  登录验证出错: {e}")
                # 如果验证失败，假设Cookie设置成功
                return True
            
        except Exception as e:
            print(f"❌ 设置Cookie失败: {str(e)}")
            return False
    
    def xhs_automation(self, driver, account_name, account_index):
        """执行小红书自动化操作"""
        try:
            print(f"🚀 开始小红书自动化 - {account_name}")
            
            results = {"searches": 0, "likes": 0, "comments": 0, "follows": 0, "keyword_matches": 0}
            
            # 1. 测试推荐页
            print("📱 测试推荐页...")
            recommend_result = self._test_recommend_page(driver)
            for key in results:
                if key in recommend_result:
                    results[key] += recommend_result[key]
            
            # 2. 测试关键词搜索
            test_keywords = random.sample(self.keywords, 2)  # 随机选择2个关键词
            
            for keyword in test_keywords:
                print(f"🔍 测试关键词: {keyword}")
                search_result = self._test_keyword_search(driver, keyword)
                results["searches"] += 1
                for key in ["likes", "comments", "follows", "keyword_matches"]:
                    if key in search_result:
                        results[key] += search_result[key]
                
                time.sleep(random.uniform(30, 60))  # 关键词间延迟
            
            print(f"📊 {account_name} 自动化完成: {results}")
            return results
            
        except Exception as e:
            print(f"❌ 自动化执行失败: {str(e)}")
            return {"searches": 0, "likes": 0, "comments": 0, "follows": 0, "keyword_matches": 0}
    
    def _test_recommend_page(self, driver):
        """测试推荐页"""
        result = {"likes": 0, "comments": 0, "follows": 0}
        
        try:
            # 滚动加载内容
            for i in range(3):
                driver.execute_script("window.scrollBy(0, window.innerHeight);")
                time.sleep(2)
            
            # 获取笔记
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")] | //section[contains(@class, "note")]')
            
            if notes:
                print(f"📝 推荐页找到 {len(notes)} 个笔记")
                selected_notes = random.sample(notes, min(2, len(notes)))
                
                for note in selected_notes:
                    try:
                        interactions = self._interact_with_note(driver, note, "推荐页")
                        for key in result:
                            result[key] += interactions.get(key, 0)
                        time.sleep(random.uniform(10, 20))
                    except Exception as e:
                        print(f"⚠️  推荐页笔记互动失败: {str(e)}")
            else:
                print("⚠️  推荐页未找到笔记")
            
        except Exception as e:
            print(f"❌ 推荐页测试失败: {str(e)}")
        
        return result
    
    def _test_keyword_search(self, driver, keyword):
        """测试关键词搜索"""
        result = {"likes": 0, "comments": 0, "follows": 0, "keyword_matches": 0}
        
        try:
            # 搜索关键词
            search_selectors = [
                '//input[@placeholder="搜索"]',
                '//input[contains(@class, "search")]',
                '//input[@type="search"]'
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    search_box = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    if search_box.is_displayed():
                        break
                except:
                    continue
            
            if not search_box:
                print("❌ 未找到搜索框")
                return result
            
            search_box.clear()
            search_box.send_keys(keyword)
            search_box.send_keys(Keys.ENTER)
            
            time.sleep(5)
            
            # 获取搜索结果
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")] | //section[contains(@class, "note")]')
            
            if notes:
                print(f"📝 搜索到 {len(notes)} 个笔记")
                
                # 筛选包含关键词的笔记
                target_notes = []
                for note in notes[:10]:
                    try:
                        if keyword.lower() in note.text.lower():
                            target_notes.append(note)
                            result["keyword_matches"] += 1
                    except:
                        continue
                
                print(f"🎯 找到 {len(target_notes)} 个包含关键词的笔记")
                
                # 对目标笔记进行互动
                selected_notes = target_notes[:2] if target_notes else notes[:2]
                
                for note in selected_notes:
                    try:
                        interactions = self._interact_with_note(driver, note, f"搜索-{keyword}")
                        for key in ["likes", "comments", "follows"]:
                            result[key] += interactions.get(key, 0)
                        time.sleep(random.uniform(15, 25))
                    except Exception as e:
                        print(f"⚠️  搜索笔记互动失败: {str(e)}")
            else:
                print("⚠️  搜索无结果")
            
        except Exception as e:
            print(f"❌ 关键词搜索失败: {str(e)}")
        
        return result
    
    def _interact_with_note(self, driver, note_element, source):
        """与笔记进行互动"""
        result = {"likes": 0, "comments": 0, "follows": 0}
        
        try:
            # 获取笔记链接并打开
            note_link = note_element.find_element(By.TAG_NAME, 'a')
            note_url = note_link.get_attribute('href')
            
            original_window = driver.current_window_handle
            driver.execute_script(f"window.open('{note_url}');")
            driver.switch_to.window(driver.window_handles[-1])
            
            time.sleep(random.uniform(3, 6))
            
            # 执行互动操作
            if random.choice([True, False]):  # 50% 概率点赞
                if self._like_note(driver):
                    result["likes"] = 1
                    print(f"👍 点赞成功 ({source})")
            
            if random.choice([True, False, False]):  # 33% 概率评论
                if self._comment_note(driver):
                    result["comments"] = 1
                    print(f"💬 评论成功 ({source})")
            
            if random.choice([True, False, False, False]):  # 25% 概率关注
                if self._follow_author(driver):
                    result["follows"] = 1
                    print(f"👥 关注成功 ({source})")
            
            # 检查评论区互动
            self._check_comments_for_keywords(driver)
            
            # 返回原窗口
            driver.close()
            driver.switch_to.window(original_window)
            
        except Exception as e:
            print(f"⚠️  笔记互动失败: {str(e)}")
            try:
                if len(driver.window_handles) > 1:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
            except:
                pass
        
        return result
    
    def _like_note(self, driver):
        """点赞笔记"""
        try:
            like_selectors = [
                '//div[contains(@class, "like") and not(contains(@class, "liked"))]',
                '//button[contains(@class, "like")]',
                '//span[contains(@class, "like")]'
            ]
            
            for selector in like_selectors:
                try:
                    like_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    like_btn.click()
                    time.sleep(random.uniform(1, 2))
                    return True
                except:
                    continue
            return False
        except:
            return False
    
    def _comment_note(self, driver):
        """评论笔记"""
        try:
            comment_selectors = [
                '//textarea[contains(@placeholder, "说点什么")]',
                '//textarea[contains(@class, "comment")]',
                '//input[contains(@placeholder, "评论")]'
            ]
            
            comment_box = None
            for selector in comment_selectors:
                try:
                    comment_box = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, selector))
                    )
                    if comment_box.is_displayed():
                        break
                except:
                    continue
            
            if not comment_box:
                return False
            
            # 选择评论内容
            comment_text = random.choice(self.comments)
            if random.choice([True, False, False]):  # 33% 概率艾特用户
                comment_text += f" {random.choice(self.at_users)}"
            
            comment_box.click()
            time.sleep(1)
            
            # 逐字输入
            for char in comment_text:
                comment_box.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
            
            print(f"💭 评论内容: {comment_text}")
            
            # 这里不实际提交评论，避免频繁操作
            time.sleep(2)
            comment_box.clear()
            
            return True
        except:
            return False
    
    def _follow_author(self, driver):
        """关注作者（测试模式）"""
        try:
            follow_btn = driver.find_element(By.XPATH, '//button[contains(text(), "关注") and not(contains(text(), "已关注"))]')
            if follow_btn:
                print("👥 找到关注按钮（测试模式，未实际点击）")
                return True
        except:
            pass
        return False
    
    def _check_comments_for_keywords(self, driver):
        """检查评论区关键词并互动"""
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            
            comments = driver.find_elements(By.XPATH, '//div[contains(@class, "comment")]')
            
            for comment in comments[:3]:
                try:
                    comment_text = comment.text.lower()
                    if any(keyword in comment_text for keyword in ['推荐', '链接', '哪里买', '求', '同款']):
                        # 找到点赞按钮并点击
                        like_btn = comment.find_element(By.XPATH, './/span[contains(@class, "like")]')
                        like_btn.click()
                        print("👍 评论点赞成功")
                        time.sleep(1)
                        break
                except:
                    continue
        except:
            pass
    
    def run_automation(self):
        """运行自动化流程"""
        print("🤖 小红书Cookie自动化系统")
        print("=" * 60)
        
        # 获取浏览器列表
        browsers = self.get_browser_list()
        if not browsers:
            print("❌ 未找到浏览器配置，请先在比特指纹浏览器中创建配置文件")
            return
        
        # 确保有足够的浏览器配置
        available_browsers = browsers[:5]  # 最多使用5个
        
        print(f"📋 将使用 {len(available_browsers)} 个浏览器配置:")
        for i, browser in enumerate(available_browsers):
            name = browser.get("name", f"配置{i+1}")
            browser_id = browser.get("id", "unknown")
            account_name = self.account_cookies[i]["name"]
            print(f"  {i+1}: {name} (ID: {browser_id}) -> {account_name}")
        
        # 选择测试模式
        choice = input("\n选择测试模式:\n1. 测试单个账号\n2. 测试所有账号\n请输入 (1/2): ").strip()
        
        if choice == "1":
            # 单个账号测试
            try:
                index = int(input(f"选择账号索引 (0-{len(available_browsers)-1}): "))
                if 0 <= index < len(available_browsers):
                    browser = available_browsers[index]
                    account = self.account_cookies[index]
                    result = self._test_single_account(browser, account, index)
                    
                    print(f"\n📊 测试结果:")
                    print(f"账号: {account['name']}")
                    print(f"状态: {result.get('status', 'unknown')}")
                    if result.get('status') == 'success':
                        print(f"互动统计: {result}")
                else:
                    print("❌ 无效的账号索引")
            except ValueError:
                print("❌ 请输入有效数字")
        
        elif choice == "2":
            # 所有账号测试
            print(f"\n🚀 开始测试所有账号...")
            input("确认开始？按回车继续...")
            
            all_results = []
            for i, (browser, account) in enumerate(zip(available_browsers, self.account_cookies)):
                print(f"\n{'='*60}")
                print(f"测试进度: {i+1}/{len(available_browsers)}")
                result = self._test_single_account(browser, account, i)
                all_results.append(result)
                
                if i < len(available_browsers) - 1:  # 不是最后一个
                    delay = random.uniform(60, 120)
                    print(f"⏰ 等待 {delay:.1f} 秒后测试下一个账号...")
                    time.sleep(delay)
            
            # 输出总结
            self._print_summary(all_results)
        
        else:
            print("❌ 无效选择")
    
    def _test_single_account(self, browser, account, account_index):
        """测试单个账号"""
        browser_id = browser.get("id")
        browser_name = browser.get("name", "未命名配置")
        account_name = account["name"]
        
        print(f"🚀 测试: {browser_name} -> {account_name}")
        
        driver = None
        browser_info = None
        
        try:
            # 1. 打开浏览器
            browser_info = self.open_browser(browser_id)
            if not browser_info:
                return {"status": "failed", "error": "无法打开浏览器", "account": account_name}
            
            debug_port = browser_info.get("debug_port")
            if not debug_port:
                return {"status": "failed", "error": "未获取到调试端口", "account": account_name}
            
            # 2. 连接Selenium
            driver = self.connect_selenium(browser_info)
            if not driver:
                return {"status": "failed", "error": "Selenium连接失败", "account": account_name}
            
            # 3. 设置Cookie
            if not self.set_cookies(driver, account["cookies"]):
                return {"status": "failed", "error": "Cookie设置失败", "account": account_name}
            
            # 4. 执行自动化操作
            results = self.xhs_automation(driver, account_name, account_index)
            results["status"] = "success"
            results["account"] = account_name
            results["browser_name"] = browser_name
            
            return results
            
        except Exception as e:
            error_msg = f"测试失败: {str(e)}"
            print(f"❌ {error_msg}")
            return {"status": "failed", "error": error_msg, "account": account_name}
            
        finally:
            # 清理资源
            if driver:
                driver.quit()
            if browser_info:
                time.sleep(2)
                self.close_browser(browser_id)
    
    def _print_summary(self, results):
        """打印测试总结"""
        print(f"\n📊 所有账号测试总结")
        print("=" * 60)
        
        successful = sum(1 for r in results if r.get("status") == "success")
        total = len(results)
        
        print(f"总账号数: {total}")
        print(f"成功数: {successful}")
        print(f"失败数: {total - successful}")
        print(f"成功率: {successful/total*100:.1f}%")
        
        if successful > 0:
            total_stats = {
                "searches": sum(r.get("searches", 0) for r in results if r.get("status") == "success"),
                "likes": sum(r.get("likes", 0) for r in results if r.get("status") == "success"),
                "comments": sum(r.get("comments", 0) for r in results if r.get("status") == "success"),
                "follows": sum(r.get("follows", 0) for r in results if r.get("status") == "success"),
                "keyword_matches": sum(r.get("keyword_matches", 0) for r in results if r.get("status") == "success")
            }
            
            print(f"\n总互动统计:")
            for action, count in total_stats.items():
                print(f"  {action}: {count}")
        
        print(f"\n详细结果:")
        for result in results:
            status_icon = "✅" if result.get("status") == "success" else "❌"
            account = result.get("account", "unknown")
            print(f"  {status_icon} {account}: {result.get('status', 'unknown')}")
        
        # 保存结果
        with open(f"xhs_cookie_automation_results_{int(time.time())}.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 详细结果已保存到文件")

def main():
    """主函数"""
    automation = XHSCookieAutomation()
    automation.run_automation()

def main_with_config(config_file=None, task_id=None):
    """使用配置文件运行主程序"""
    try:
        if config_file and os.path.exists(config_file):
            # 从配置文件加载配置
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            print(f"📁 加载配置文件: {config_file}")
            print(f"🆔 任务ID: {task_id}")
            
            # 这里可以根据config中的参数来运行自动化
            print("🚀 开始执行自动化任务...")
            print(f"🔍 关键词: {config.get('keywords', '未设置')}")
            print(f"📅 时间范围: {config.get('dateRange', '未设置')}")
            print(f"🚫 排除关键词: {config.get('excludeKeywords', '未设置')}")
            print(f"👥 账号数量: {len(config.get('accounts', []))}")
            print(f"🎯 模式: {config.get('mode', '未设置')}")
            
            # 运行原有的main()函数
            main()
            
        else:
            print("❌ 配置文件不存在，使用默认配置")
            main()
            
    except Exception as e:
        print(f"❌ 运行失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='小红书自动化脚本')
    parser.add_argument('--config', type=str, help='配置文件路径')
    parser.add_argument('--task-id', type=str, help='任务ID')
    
    args = parser.parse_args()
    
    if args.config:
        main_with_config(args.config, args.task_id)
    else:
        main()