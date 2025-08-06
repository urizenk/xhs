# 🚀 小乔获客系统 - Electron版使用指南

## 快速启动

### 方式一：使用批处理文件（推荐）
双击运行 `start-electron.bat` 文件即可启动应用。

### 方式二：命令行启动
```bash
# 开发模式（需要同时运行Next.js和Electron）
npm run electron-dev

# 或者分别启动
npm run dev     # 终端1
npm run electron # 终端2
```

## 🎯 主要功能

### 1. 界面布局
- **左侧导航栏**：功能模块选择
  - 📊 笔记采集
  - 👀 笔记监控  
  - 👥 群控留痕
  - 📉 竞降笔记
  - ✍️ 原创笔记
  - ❓ Help

- **顶部控制区**：任务配置
  - 🔍 笔记关键词输入
  - 📅 时间范围选择
  - 🚫 排除关键词设置
  - ▶️ 开始/停止按钮

- **主内容区**：
  - 📋 账号配置表格
  - 📊 实时进度监控
  - 📈 统计信息面板

### 2. 核心功能

#### 📊 笔记采集
1. 输入目标关键词（如：重庆旅游）
2. 设置采集时间范围
3. 配置排除关键词
4. 选择工作模式：
   - ✅ 推荐页模式
   - 🔍 搜索词模式
   - 📥 采集数据
   - 📄 添加详细页数据
   - 💾 备份选项

#### 👥 账号管理
- 添加/编辑/删除小红书账号
- 账号状态监控（就绪/进行中/已完成/错误）
- 进度条实时显示
- 批量操作支持

#### 📈 实时监控
- 总任务数统计
- 已完成任务数
- 正在运行任务数
- 错误任务数
- 实时进度更新

## 🔧 技术架构

### Electron 主进程
- `electron-main.js` - 主窗口管理
- `preload.js` - 安全的API暴露
- IPC通信处理

### 渲染进程
- Next.js React应用
- Antd UI组件库
- TypeScript类型安全

### Python自动化
- BitBrowser API集成
- Selenium网页自动化
- Cookie管理和登录
- 多账号并发处理

## 🛠️ 配置说明

### BitBrowser配置
1. 启动BitBrowser应用
2. 开启本地API服务
3. 设置API Token: `317f45bce167488a8eecf9c3e00d4d62`
4. 创建浏览器配置文件
5. 配置小红书账号Cookie

### 账号Cookie配置
需要手动获取小红书账号的Cookie并配置到系统中：
```
a1=xxx; web_session=xxx; x-user-id-creator.xiaohongshu.com=xxx; ...
```

## 📝 使用流程

### 1. 环境准备
- [x] 安装BitBrowser
- [x] 配置API Token
- [x] 准备小红书账号Cookie
- [x] 启动Electron应用

### 2. 配置任务
1. 在左侧选择"笔记采集"
2. 输入关键词：`重庆旅游`
3. 设置时间范围（可选）
4. 配置排除关键词（可选）
5. 选择工作模式

### 3. 运行任务
1. 点击"开始"按钮
2. 观察实时进度和状态
3. 查看统计信息
4. 需要时点击"停止"

### 4. 监控结果
- 实时进度条显示
- 控制台日志输出
- 系统通知提醒
- 任务完成统计

## 🚨 注意事项

### 安全使用
- 遵守小红书使用条款
- 合理控制操作频率
- 避免过度自动化

### 性能优化
- 建议使用代理IP
- 设置合理的延迟时间
- 定期更新Cookie

### 故障排除
1. **Electron启动失败**
   - 检查Node.js版本 >= 18
   - 重新安装依赖：`npm install`

2. **BitBrowser连接失败**
   - 确认BitBrowser已启动
   - 检查API Token配置
   - 验证端口54345是否开放

3. **Python脚本错误**
   - 检查Python环境
   - 安装依赖：`pip install -r requirements.txt`
   - 确认ChromeDriver版本匹配

## 🏗️ 开发说明

### 项目结构
```
├── electron-main.js          # Electron主进程
├── preload.js               # 预加载脚本
├── src/app/dashboard/       # React界面
├── script/                  # Python自动化脚本
└── start-electron.bat       # 启动脚本
```

### 构建打包
```bash
# 构建生产版本
npm run build-electron

# 创建安装包
npm run dist
```

## 📞 技术支持

如遇问题，请检查：
1. 控制台错误信息
2. BitBrowser连接状态
3. Python脚本日志
4. 系统环境配置

---

🎉 **小乔获客系统 - 让小红书营销更简单！**