#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动设置测试 - 脚本自动创建比特指纹浏览器配置并运行测试
"""

import requests
import json
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

class AutoSetupTest:
    """自动设置测试系统"""
    
    def __init__(self):
        self.api_url = "http://127.0.0.1:54345"
        self.api_token = "317f45bce167488a8eecf9c3e00d4d62"
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_token,
            'Content-Type': 'application/json'
        })
        
        # 5个账号配置
        self.test_configs = [
            {
                "name": "小红书测试账号1",
                "cookies": "a1=196ec0jlhfqiwiixjrvc5xpaejvo04prpkypbchw; abRequestId=7rbwyteob7hbhcd2gyfpwd98sgjzxoats1ajmai6b7lamwq6a128zkxziniqreo3; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133154135335612phnorqktdglxttr3; acw_tc=0a4a3bd217532457405186434e0c22596ea2ab5b43fda8942b3e85e12b75ce; customer-sso-sid=68c517530133154135335611shh2f99zh1ovc4o5; customerClientId=204148432609038; galaxy.creator.beaker.session.id=1753245749021000242296; galaxy_creator_session_id=ojyFN1A7vhQeivbcA0MXrS74MhKQkaXOXUL7; gid=c6s77ol9phy057stvio5zf03k7hznkhl54i1994m7k4064e6dxobcdn5j7x083rcpyy98ita; loadts=1753245739728; sec_poison_id=7a01a633-96a6-4bb6-942f-91e090716eaf; unread={\"ub\":\"6809b4a3000000001yeard26\",\"ue\":\"680c56270000000016u9vglu\",\"uc\":29}; webBuild=4.62.3; webId=b4taj309tngp5qc0yqe2hnj8wxd837uf; web_session=040069b92b8e132b1f105d20b53a4b886048b0; websectiga=eahzjbhhb66t6bw7r9siqs5lfrnpzapeiu1q0e224ulyamf07em8rgpfqx5yj7d5; x-user-id-creator.xiaohongshu.com=685fcd5b000000001e014f46; xsecappid=xhs-pc-web"
            },
            {
                "name": "小红书测试账号2",
                "cookies": "a1=196ec05zaz9dfg4fz86u6msgtkct42uovtdlzdbi; abRequestId=t55gpvyuxoo1s3fdmzgorjlpy03rpt0v3w0squntitxoy7gv63to8i9tqcf34o7q; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133214353164757yjcetgksniaezkod; acw_tc=0a0bb0f117532457443974021e46d86f2c93fafb39fd09a6e9d8e7b5fbbce3; customer-sso-sid=68c517530133214353164756z51hwwchxtvgqs8s; customerClientId=508016510170088; galaxy.creator.beaker.session.id=1753245763546059644824; galaxy_creator_session_id=DFLVFoONmjHOknOXTaOwJAKNIUe1So3A1Fgc; gid=ykdrqrwf4zdphxtw2jq4ulbkrz1rmo7v7z9ilt89m6oeifwmgz7jlczqrw2dlda7h2h813ye; loadts=1753245741899; sec_poison_id=b31f4f6d-e85b-4dcf-9c40-57f49c84707e; unread={\"ub\":\"6809b4a3000000001cs3bwxq\",\"ue\":\"680c5627000000001k83fznd\",\"uc\":29}; webBuild=4.62.3; webId=ximv2yk675veo8d34rn1ltvxbpx02blh; web_session=040069b92b8e0b272cfe2820b53a4bb57dc1fc; websectiga=so3ka61nxoljhtxa52uhlxh2ujz9ze7flys7cyyhjhycmyxhb84oze29qm2bwpwr; x-user-id-creator.xiaohongshu.com=685fcd43000000001d017ca8; xsecappid=xhs-pc-web"
            },
            {
                "name": "小红书测试账号3",
                "cookies": "a1=196ec03uxqwkg9tfmiyaajrtzwim62pdsmpglvjz; abRequestId=4n7xzrmxoopfw11z0aq1aquoks1e4vp4lets5opdvvb3j4hkwiy3ac66416trsnl; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133158518589830bj47pdauf1evknph; acw_tc=0ad595c917532457414766548edbb19feeab0950ba9953f92d9f7d2d958b43; customer-sso-sid=68c517530133158523074008meb0ibzp2qwzpsef; customerClientId=609504427867381; galaxy.creator.beaker.session.id=1753245750763090615712; galaxy_creator_session_id=NlC89EeZ8NMGX3To6rMLLhXyTloRTlGmSxFp; gid=7yyx5i9dra78vlt7xzc93tg8upnuh2j1xqgzyead01t2z12bnzqeupo3o5rt273py3t0mw6u; loadts=1753245740621; sec_poison_id=a7edba2a-4f00-479c-ba20-e09934d5b0ff; unread={\"ub\":\"6809b4a3000000001pj9rjnh\",\"ue\":\"680c5627000000001h0mqpe1\",\"uc\":29}; webBuild=4.62.3; webId=ysxeu79shunieptshn2mkpdu5oj9qymh; web_session=040069b92b8c8e2701855c20b53a4be1e4448a; websectiga=srdlieqmrym5q5ckwv0fapxlshhqvx3vh8hiaatgpadkh2mm179cvjz0svj6ectj; x-user-id-creator.xiaohongshu.com=685fcfc6000000001d0151d3; xsecappid=xhs-pc-web"
            },
            {
                "name": "小红书测试账号4",
                "cookies": "a1=196ec0l4zxsvfg2pjm56rvselnoz50gqenbmiwhs; abRequestId=s0h1aual1ynimvfxp67z922lgvbbmi8njxymuwavsey50r857ejbnbc144isv318; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133154228106704s9imfi84xmewsc2q; acw_tc=0ad59c9a17532457412623351e6ce021b284761a71bffb3ddfaeea7c423004; customer-sso-sid=68c517530133154223622527t4dqejrqiwdbobxm; customerClientId=754907791533121; galaxy.creator.beaker.session.id=1753245749702096268107; galaxy_creator_session_id=TyLAUnwtW45FDR7Yafr1zYKXTQ1mnIcXt5uF; gid=hucmtwgowatb0z4xas39shq87sgsblfglgklhiy4e4ssnl5cbvcgndgwyreue2g2d5cm646r; loadts=1753245740462; sec_poison_id=85642ddc-a048-4cc7-8a22-b3519c3aef66; unread={\"ub\":\"6809b4a3000000001wolzbc6\",\"ue\":\"680c5627000000001iw3jhh0\",\"uc\":29}; webBuild=4.62.3; webId=jv48njxtk2sno8z9w169u7vygx3j4myi; web_session=040069b92b8b893fe8725d20b53a4b523566bf; websectiga=qcbnk8gmo7zudjuladhz62bgo5walurpooqcgi7a8yl9vhg1tdehyxmhu797sbaz; x-user-id-creator.xiaohongshu.com=685fc8c1000000001b01b824; xsecappid=xhs-pc-web"
            },
            {
                "name": "小红书测试账号5",
                "cookies": "a1=196ec0j74cemmpervrg4ddigzmew50cxtasmefdu; abRequestId=rn4ghd2nhubr08vn1s7hdruu5pclu854k017rw31e7jxdgb9u62s6ofdthnrnjmo; access-token-creator.xiaohongshu.com=customer.creator.AT-68c517530133231537518153a65uh6na1rlqdxip; acw_tc=0ad6fbe217532457483628530e2dbcf01f67da8c4152892a5a00a17d9a1d6a; customer-sso-sid=68c517530133231533033963k5zvyl9rlnr4myrt; customerClientId=420768941149053; galaxy.creator.beaker.session.id=1753245767731069447977; galaxy_creator_session_id=AvMEQZhoANLE2KfOo22X9SF79VahKCHbNtH8; gid=7jcpvedinz775fmldfosnbtk8x9bbas9lhmtzjv5e24xi4n0sy7p6iwgl1dz59eyabsszsr8; loadts=1753245742300; sec_poison_id=685e8ea8-d36f-452b-8449-01c16b6a6a9a; unread={\"ub\":\"6809b4a3000000001fzjt65s\",\"ue\":\"680c5627000000001nfjx9og\",\"uc\":29}; webBuild=4.62.3; webId=z3cksvpkkxrzkb4q3mb4ijq77txkk5v6; web_session=040069b92b8c8d3c5ed92c20b53a4b028becba; websectiga=vvj2k733w7rfthvns3gzvowu4tqtige8apvl1zrqglatkidykpxnztkyyx3oazl1; x-user-id-creator.xiaohongshu.com=685fcfc5000000001b020e8f; xsecappid=xhs-pc-web"
            }
        ]
        
        self.keywords = ["美妆推荐", "护肤心得", "穿搭分享"]
        self.comments = [
            "这个推荐太实用了！👍",
            "学到了，收藏起来慢慢看",
            "请问这个在哪里可以买到？",
            "效果真的这么好吗？想试试",
            "感谢分享，关注了！"
        ]
    
    def create_browser_profile(self, name, index):
        """创建浏览器配置文件"""
        try:
            # 构建配置数据
            profile_data = {
                "name": name,
                "domain_name": "www.xiaohongshu.com",
                "open_urls": ["https://www.xiaohongshu.com"],
                "user_agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "resolution": f"{1280 + index * 40}x{720 + index * 20}",  # 每个配置不同分辨率
                "timezone": ["Asia/Shanghai", "Asia/Tokyo", "Asia/Seoul", "Asia/Hong_Kong", "Asia/Singapore"][index],
                "language": "zh-CN,zh;q=0.9,en;q=0.8",
                "canvas": "random",
                "webgl": "random",
                "audio": "random"
            }
            
            response = self.session.post(f"{self.api_url}/browser/create", json=profile_data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    browser_id = result.get("data", {}).get("id")
                    print(f"✅ 创建配置成功: {name} (ID: {browser_id})")
                    return browser_id
                else:
                    print(f"❌ 创建配置失败: {result.get('msg')}")
            else:
                print(f"❌ 创建配置API调用失败: {response.status_code}")
                
        except Exception as e:
            print(f"❌ 创建配置异常: {str(e)}")
        
        return None
    
    def auto_setup_and_test(self):
        """自动设置并测试"""
        print("🤖 自动设置测试系统")
        print("=" * 50)
        
        created_profiles = []
        
        try:
            # 1. 自动创建5个配置文件
            print("📝 正在自动创建比特指纹浏览器配置...")
            
            for i, config in enumerate(self.test_configs):
                print(f"\n创建配置 {i+1}/5: {config['name']}")
                browser_id = self.create_browser_profile(config['name'], i)
                
                if browser_id:
                    created_profiles.append({
                        "id": browser_id,
                        "name": config['name'],
                        "cookies": config['cookies']
                    })
                    time.sleep(2)  # 创建间隔
                else:
                    print(f"⚠️  配置 {config['name']} 创建失败，跳过")
            
            if not created_profiles:
                print("❌ 没有成功创建任何配置文件")
                return
            
            print(f"\n✅ 成功创建 {len(created_profiles)} 个配置文件")
            
            # 2. 选择测试模式
            print(f"\n📋 可用配置:")
            for i, profile in enumerate(created_profiles):
                print(f"  {i}: {profile['name']} (ID: {profile['id']})")
            
            choice = input(f"\n选择测试:\n1. 测试单个配置\n2. 快速测试所有配置\n请输入 (1/2): ").strip()
            
            if choice == "1":
                # 单个测试
                try:
                    index = int(input(f"选择配置索引 (0-{len(created_profiles)-1}): "))
                    if 0 <= index < len(created_profiles):
                        self.test_single_profile(created_profiles[index])
                    else:
                        print("❌ 无效索引")
                except ValueError:
                    print("❌ 请输入有效数字")
            
            elif choice == "2":
                # 所有测试
                print(f"\n🚀 开始快速测试所有配置...")
                input("按回车开始...")
                
                results = []
                for i, profile in enumerate(created_profiles):
                    print(f"\n{'='*50}")
                    print(f"测试进度: {i+1}/{len(created_profiles)}")
                    result = self.test_single_profile(profile)
                    results.append(result)
                    
                    if i < len(created_profiles) - 1:
                        print("⏰ 等待30秒后测试下一个...")
                        time.sleep(30)
                
                self.print_test_summary(results)
            
            else:
                print("❌ 无效选择")
            
        except KeyboardInterrupt:
            print("\n\n⚠️  用户中断测试")
        
        except Exception as e:
            print(f"\n❌ 系统异常: {str(e)}")
        
        finally:
            # 清理创建的配置（可选）
            cleanup = input(f"\n是否删除测试配置文件? (y/n): ").strip().lower()
            if cleanup == 'y':
                self.cleanup_profiles(created_profiles)
    
    def test_single_profile(self, profile):
        """测试单个配置文件"""
        profile_id = profile["id"]
        profile_name = profile["name"]
        cookies = profile["cookies"]
        
        print(f"🚀 测试配置: {profile_name}")
        
        driver = None
        browser_info = None
        
        try:
            # 1. 打开浏览器
            browser_info = self.open_browser(profile_id)
            if not browser_info:
                return {"status": "failed", "error": "无法打开浏览器", "profile": profile_name}
            
            debug_port = browser_info.get("debug_port")
            print(f"📡 调试端口: {debug_port}")
            
            # 2. 连接Selenium
            driver = self.connect_selenium(debug_port)
            if not driver:
                return {"status": "failed", "error": "Selenium连接失败", "profile": profile_name}
            
            # 3. 设置Cookie并测试
            result = self.quick_xhs_test(driver, cookies, profile_name)
            result["profile"] = profile_name
            
            return result
            
        except Exception as e:
            error_msg = f"测试失败: {str(e)}"
            print(f"❌ {error_msg}")
            return {"status": "failed", "error": error_msg, "profile": profile_name}
            
        finally:
            # 清理
            if driver:
                driver.quit()
            if browser_info:
                time.sleep(2)
                self.close_browser(profile_id)
    
    def quick_xhs_test(self, driver, cookies, profile_name):
        """快速小红书测试"""
        try:
            print(f"🌐 访问小红书...")
            driver.get("https://www.xiaohongshu.com")
            time.sleep(3)
            
            # 设置Cookie
            print(f"🔐 设置Cookie...")
            cookie_pairs = cookies.split('; ')
            for cookie_pair in cookie_pairs:
                if '=' in cookie_pair:
                    name, value = cookie_pair.split('=', 1)
                    try:
                        driver.add_cookie({
                            'name': name.strip(),
                            'value': value.strip(),
                            'domain': '.xiaohongshu.com'
                        })
                    except:
                        pass
            
            # 刷新页面
            driver.refresh()
            time.sleep(3)
            
            # 检查是否登录成功
            if "登录" in driver.page_source:
                print("⚠️  Cookie可能已过期，需要重新登录")
                login_status = "cookie_expired"
            else:
                print("✅ Cookie有效，已登录")
                login_status = "logged_in"
            
            # 快速测试搜索功能
            print(f"🔍 测试搜索功能...")
            search_result = self.test_search(driver, "美妆")
            
            # 快速测试互动功能
            print(f"💫 测试互动功能...")
            interaction_result = self.test_interaction(driver)
            
            result = {
                "status": "success",
                "login_status": login_status,
                "search_works": search_result,
                "interaction_works": interaction_result,
                "profile": profile_name
            }
            
            print(f"✅ {profile_name} 测试完成")
            return result
            
        except Exception as e:
            print(f"❌ 快速测试失败: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def test_search(self, driver, keyword):
        """测试搜索功能"""
        try:
            search_box = driver.find_element(By.XPATH, '//input[@placeholder="搜索"]')
            search_box.clear()
            search_box.send_keys(keyword)
            search_box.send_keys(Keys.ENTER)
            
            time.sleep(3)
            
            # 检查是否有搜索结果
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")]')
            
            if notes:
                print(f"✅ 搜索成功，找到 {len(notes)} 个结果")
                return True
            else:
                print("⚠️  搜索无结果")
                return False
                
        except Exception as e:
            print(f"❌ 搜索测试失败: {str(e)}")
            return False
    
    def test_interaction(self, driver):
        """测试基础互动功能"""
        try:
            # 滚动页面
            driver.execute_script("window.scrollBy(0, 500);")
            time.sleep(2)
            
            # 查找笔记
            notes = driver.find_elements(By.XPATH, '//div[contains(@class, "note-item")] | //a[contains(@class, "cover")]')
            
            if notes:
                # 尝试点击第一个笔记
                first_note = notes[0]
                note_link = first_note.find_element(By.TAG_NAME, 'a')
                note_url = note_link.get_attribute('href')
                
                # 在新窗口打开
                driver.execute_script(f"window.open('{note_url}');")
                driver.switch_to.window(driver.window_handles[-1])
                
                time.sleep(3)
                
                # 检查页面是否正常加载
                if "小红书" in driver.title:
                    print("✅ 笔记页面加载成功")
                    
                    # 查找点赞按钮（不实际点击）
                    like_buttons = driver.find_elements(By.XPATH, '//div[contains(@class, "like")] | //button[contains(@class, "like")]')
                    if like_buttons:
                        print("✅ 找到点赞按钮")
                    
                    # 查找评论框（不实际评论）
                    comment_boxes = driver.find_elements(By.XPATH, '//textarea[contains(@placeholder, "说点什么")] | //input[contains(@placeholder, "评论")]')
                    if comment_boxes:
                        print("✅ 找到评论框")
                    
                    # 关闭窗口
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    
                    return True
                else:
                    print("❌ 笔记页面加载失败")
                    return False
            else:
                print("⚠️  未找到可互动的笔记")
                return False
                
        except Exception as e:
            print(f"❌ 互动测试失败: {str(e)}")
            return False
    
    def open_browser(self, browser_id):
        """打开浏览器"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/open", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    return result.get("data", {})
                else:
                    print(f"❌ 打开浏览器失败: {result.get('msg')}")
            else:
                print(f"❌ 打开浏览器API失败: {response.status_code}")
        except Exception as e:
            print(f"❌ 打开浏览器异常: {str(e)}")
        return None
    
    def close_browser(self, browser_id):
        """关闭浏览器"""
        try:
            data = {"id": browser_id}
            response = self.session.post(f"{self.api_url}/browser/close", json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print(f"✅ 浏览器已关闭")
                    return True
        except Exception as e:
            print(f"❌ 关闭浏览器异常: {str(e)}")
        return False
    
    def connect_selenium(self, debug_port):
        """连接Selenium"""
        try:
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            
            driver = webdriver.Chrome(options=options)
            print(f"✅ Selenium连接成功")
            return driver
        except Exception as e:
            print(f"❌ Selenium连接失败: {str(e)}")
            return None
    
    def cleanup_profiles(self, profiles):
        """清理测试配置文件"""
        print(f"\n🧹 清理测试配置文件...")
        
        for profile in profiles:
            try:
                data = {"id": profile["id"]}
                response = self.session.post(f"{self.api_url}/browser/delete", json=data)
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("success"):
                        print(f"✅ 已删除: {profile['name']}")
                    else:
                        print(f"❌ 删除失败: {profile['name']} - {result.get('msg')}")
                else:
                    print(f"❌ 删除API失败: {profile['name']}")
                    
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ 删除异常: {profile['name']} - {str(e)}")
    
    def print_test_summary(self, results):
        """打印测试总结"""
        print(f"\n📊 测试总结")
        print("=" * 50)
        
        successful = sum(1 for r in results if r.get("status") == "success")
        total = len(results)
        
        print(f"总配置数: {total}")
        print(f"成功数: {successful}")
        print(f"成功率: {successful/total*100:.1f}%")
        
        print(f"\n详细结果:")
        for result in results:
            status_icon = "✅" if result.get("status") == "success" else "❌"
            profile = result.get("profile", "unknown")
            
            if result.get("status") == "success":
                login = "✅" if result.get("login_status") == "logged_in" else "⚠️"
                search = "✅" if result.get("search_works") else "❌"
                interaction = "✅" if result.get("interaction_works") else "❌"
                print(f"  {status_icon} {profile}: 登录{login} 搜索{search} 互动{interaction}")
            else:
                print(f"  {status_icon} {profile}: {result.get('error', 'unknown error')}")

def main():
    """主函数"""
    tester = AutoSetupTest()
    tester.auto_setup_and_test()

if __name__ == "__main__":
    main()