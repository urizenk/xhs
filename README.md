# 小红书自动化工具

基于 Next.js + Prisma + Python 的小红书自动化工具，集成笔记采集、评论监控、群控留痕等功能。

## 功能特性

- 🔍 **笔记采集+评论采集**: 自动采集小红书笔记内容和评论信息
- 👀 **笔记新评论监控**: 实时监控指定笔记的新评论
- 👥 **群控留痕**: 多账号自动化管理，批量操作
- 🚀 **搬运全网爆款笔记**: 自动识别和采集热门内容
- 📝 **原创笔记发布**: 批量发布原创内容到小红书

## 技术栈

- **前端**: Next.js 14 + TypeScript + Antd + Tailwind CSS
- **后端**: Next.js API Routes
- **数据库**: SQLite + Prisma ORM
- **自动化**: Python + Selenium + BitBrowser
- **部署**: Node.js

## 项目结构

```
├── src/
│   ├── app/                 # Next.js 应用路由
│   │   ├── api/            # API 接口
│   │   ├── dashboard/      # 管理面板
│   │   └── page.tsx        # 首页
│   ├── lib/                # 工具库
│   │   ├── database.ts     # 数据库配置
│   │   ├── puppeteer.ts    # 浏览器管理
│   │   └── python-bridge.ts # Python 脚本桥接
│   └── types/              # TypeScript 类型定义
├── script/                 # Python 自动化脚本
│   ├── xhs_cookie_automation.py  # 主自动化脚本
│   ├── config/             # 配置文件
│   └── ...                 # 其他脚本
├── prisma/                 # 数据库模式
└── package.json
```

## 快速开始

### 1. 安装依赖

```bash
# 安装 Node.js 依赖
npm install

# 安装 Python 依赖
cd script
pip install -r requirements.txt
```

### 2. 环境配置

```bash
# 初始化数据库
npx prisma generate
npx prisma db push
```

### 3. BitBrowser 配置

1. 下载并安装 [BitBrowser](https://www.bitbrowser.cn/)
2. 启动 BitBrowser 并开启本地API
3. 在 BitBrowser 中创建浏览器配置文件
4. 配置小红书账号的 Cookies

### 4. 启动应用

```bash
# 启动开发服务器
npm run dev
```

访问 http://localhost:3000 查看应用。

## 使用说明

### 1. 访问管理面板

点击首页的"开始使用"按钮，进入管理面板 `/dashboard`

### 2. 配置账号

在管理面板中配置您的小红书账号信息：
- 用户名
- 密码
- Cookies（从浏览器获取）
- 代理配置（可选）

### 3. 启动任务

1. 输入笔记关键词
2. 设置时间范围
3. 配置排除关键词
4. 选择工作模式（推荐页/搜索词/两者）
5. 点击"开始"按钮启动任务

### 4. 监控进度

- 实时查看任务执行进度
- 查看统计信息（总任务数、已完成、进行中、错误）
- 随时停止正在运行的任务

## API 接口

### 自动化控制

- `POST /api/automation/start` - 启动自动化任务
- `POST /api/automation/stop` - 停止自动化任务
- `GET /api/automation/status` - 获取任务状态

### 账号管理

- `GET /api/accounts` - 获取账号列表
- `POST /api/accounts` - 创建新账号
- `PUT /api/accounts/[id]` - 更新账号
- `DELETE /api/accounts/[id]` - 删除账号

## Python 脚本

### 主要脚本

- `xhs_cookie_automation.py` - 主自动化脚本
- `test_api_connection.py` - BitBrowser 连接测试
- `bitbrowser_correct_api.py` - BitBrowser API 接口

### 配置文件

- `config/accounts.json` - 账号配置
- `config/profiles.json` - 浏览器配置文件
- `config/keywords.txt` - 关键词列表
- `config/actions.json` - 操作配置

## 开发指南

### 添加新功能

1. 在 `src/types/` 中定义类型
2. 在 `src/app/api/` 中创建 API 接口
3. 在 `src/app/dashboard/` 中添加 UI 组件
4. 在 `script/` 中实现 Python 自动化逻辑

### 数据库操作

```bash
# 查看数据库
npx prisma studio

# 重置数据库
npx prisma db push --force-reset

# 生成客户端
npx prisma generate
```

## 注意事项

1. **合规使用**: 请确保遵守小红书的使用条款和相关法律法规
2. **频率控制**: 合理设置操作频率，避免触发反作弊机制
3. **账号安全**: 妥善保管账号信息，定期更新 Cookies
4. **代理使用**: 建议使用代理IP，分散请求来源

## 故障排除

### BitBrowser 连接失败

1. 确认 BitBrowser 已启动
2. 检查本地API是否开启
3. 验证 API Token 是否正确
4. 确认防火墙设置

### Python 脚本执行失败

1. 检查 Python 环境和依赖
2. 确认 ChromeDriver 版本匹配
3. 检查账号 Cookies 是否有效
4. 查看控制台错误日志

### 任务执行异常

1. 检查网络连接
2. 验证账号状态
3. 确认目标页面结构是否变化
4. 调整延迟和重试参数

## 更新日志

### v1.0.0 (2025-01-05)

- ✅ 基础项目架构搭建
- ✅ BitBrowser API 集成
- ✅ Cookie 自动化登录
- ✅ 管理面板界面
- ✅ 任务状态监控
- 🚧 笔记采集功能开发中

## 许可证

本项目仅供学习和研究使用，请勿用于商业用途。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请通过以下方式联系：

- GitHub Issues
- 邮箱: your-email@example.com