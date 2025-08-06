# 设计文档

## 概述

小红书自动化工具采用Next.js全栈框架开发，集成Puppeteer进行浏览器自动化，使用SQLite作为数据存储。该架构提供了前后端一体化的解决方案，降低了技术复杂度，同时完全支持多线程处理和指纹浏览器控制。

## 架构

### 技术栈
- **前端框架**: Next.js 14 (App Router)
- **UI组件库**: Ant Design + Tailwind CSS
- **浏览器自动化**: Puppeteer + puppeteer-extra-plugin-stealth
- **数据库**: SQLite + Prisma ORM
- **多线程处理**: Node.js Worker Threads
- **状态管理**: Zustand
- **实时通信**: Server-Sent Events (SSE)

### 系统架构图

```mermaid
graph TB
    A[用户界面 - Next.js Pages] --> B[API Routes - Next.js API]
    B --> C[业务逻辑层]
    C --> D[多线程工作池]
    C --> E[数据访问层 - Prisma]
    D --> F[Puppeteer浏览器控制]
    E --> G[SQLite数据库]
    F --> H[指纹浏览器实例]
    B --> I[SSE实时通信]
    I --> A
```

## 组件和接口

### 前端组件结构

```
src/
├── app/                    # Next.js App Router
│   ├── page.tsx           # 主页面
│   ├── dashboard/         # 功能面板
│   ├── api/               # API路由
│   └── globals.css        # 全局样式
├── components/            # 可复用组件
│   ├── Layout/           # 布局组件
│   ├── NoteCollector/    # 笔记采集组件
│   ├── CommentMonitor/   # 评论监控组件
│   ├── GroupControl/     # 群控留痕组件
│   ├── ContentMover/     # 内容搬运组件
│   └── Publisher/        # 发布组件
├── lib/                  # 工具库
│   ├── database.ts       # 数据库连接
│   ├── puppeteer.ts      # 浏览器控制
│   ├── workers/          # 工作线程
│   └── utils.ts          # 工具函数
└── types/                # TypeScript类型定义
```

### API接口设计

#### 笔记采集接口
```typescript
// POST /api/notes/collect
interface CollectRequest {
  keywords: string[];
  maxCount: number;
  includeComments: boolean;
}

interface CollectResponse {
  taskId: string;
  status: 'started' | 'running' | 'completed' | 'failed';
  progress: number;
  collectedCount: number;
}
```

#### 评论监控接口
```typescript
// POST /api/comments/monitor
interface MonitorRequest {
  noteIds: string[];
  interval: number; // 监控间隔(分钟)
}

// GET /api/comments/monitor/status
interface MonitorStatus {
  isRunning: boolean;
  monitoredNotes: number;
  newCommentsCount: number;
  lastCheckTime: string;
}
```

#### 群控留痕接口
```typescript
// POST /api/group-control/start
interface GroupControlRequest {
  accounts: AccountInfo[];
  targetNotes: string[];
  actions: ActionType[];
  schedule: ScheduleConfig;
}

interface AccountInfo {
  id: string;
  username: string;
  cookies: string;
  proxy?: ProxyConfig;
}
```

## 数据模型

### 数据库Schema (Prisma)

```prisma
model Note {
  id          String   @id @default(cuid())
  title       String
  content     String
  author      String
  authorId    String
  imageUrls   String[] // JSON array
  tags        String[] // JSON array
  likeCount   Int      @default(0)
  commentCount Int     @default(0)
  shareCount  Int      @default(0)
  url         String   @unique
  contentHash String   @unique // MD5 hash for deduplication
  platform    String   @default("xiaohongshu")
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
  
  comments    Comment[]
  
  @@map("notes")
}

model Comment {
  id          String   @id @default(cuid())
  noteId      String
  content     String
  author      String
  authorId    String
  likeCount   Int      @default(0)
  contentHash String   @unique // MD5 hash for deduplication
  createdAt   DateTime @default(now())
  
  note        Note     @relation(fields: [noteId], references: [id])
  
  @@map("comments")
}

model Account {
  id          String   @id @default(cuid())
  username    String   @unique
  password    String   // 加密存储
  cookies     String?  // JSON string
  proxy       String?  // JSON string
  status      String   @default("active") // active, banned, error
  lastUsed    DateTime?
  createdAt   DateTime @default(now())
  
  @@map("accounts")
}

model Task {
  id          String   @id @default(cuid())
  type        String   // collect, monitor, group-control, move, publish
  status      String   @default("pending") // pending, running, completed, failed
  progress    Int      @default(0)
  config      String   // JSON configuration
  result      String?  // JSON result
  error       String?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
  
  @@map("tasks")
}
```

## 错误处理

### 错误类型定义
```typescript
enum ErrorType {
  NETWORK_ERROR = 'NETWORK_ERROR',
  AUTH_ERROR = 'AUTH_ERROR',
  RATE_LIMIT = 'RATE_LIMIT',
  CAPTCHA_REQUIRED = 'CAPTCHA_REQUIRED',
  ACCOUNT_BANNED = 'ACCOUNT_BANNED',
  CONTENT_DUPLICATE = 'CONTENT_DUPLICATE',
  BROWSER_ERROR = 'BROWSER_ERROR'
}

interface AppError {
  type: ErrorType;
  message: string;
  details?: any;
  timestamp: Date;
}
```

### 错误处理策略
1. **网络错误**: 自动重试机制，最多3次
2. **验证码**: 暂停任务，通知用户手动处理
3. **账号封禁**: 自动切换到备用账号
4. **内容重复**: 跳过处理，记录日志
5. **浏览器崩溃**: 重启浏览器实例

## 测试策略

### 单元测试
- 使用Jest + Testing Library
- 覆盖核心业务逻辑函数
- 数据库操作测试
- API接口测试

### 集成测试
- Puppeteer自动化流程测试
- 多线程任务处理测试
- 数据去重功能测试

### 端到端测试
- 使用Playwright测试完整用户流程
- 模拟真实用户操作场景

### 测试文件结构
```
__tests__/
├── unit/
│   ├── lib/
│   └── components/
├── integration/
│   ├── api/
│   └── database/
└── e2e/
    └── user-flows/
```

## 性能优化

### 多线程处理
```typescript
// lib/workers/collector-worker.ts
import { Worker, isMainThread, parentPort, workerData } from 'worker_threads';

if (!isMainThread) {
  // Worker线程逻辑
  const { keywords, maxCount } = workerData;
  
  async function collectNotes() {
    // 笔记采集逻辑
    const results = await performCollection(keywords, maxCount);
    parentPort?.postMessage({ type: 'progress', data: results });
  }
  
  collectNotes();
}
```

### 数据库优化
- 使用索引优化查询性能
- 实现连接池管理
- 批量插入操作
- 定期清理过期数据

### 浏览器资源管理
- 浏览器实例池管理
- 页面复用机制
- 内存监控和清理
- 请求拦截优化

## 安全考虑

### 数据安全
- 账号密码加密存储
- Cookie信息加密
- 敏感数据脱敏

### 反检测机制
- 使用puppeteer-extra-plugin-stealth
- 随机化用户行为模式
- IP代理轮换
- 请求频率控制

### 访问控制
- 本地应用，无需复杂权限系统
- 数据文件访问权限控制
- 配置文件安全存储