// 基础数据类型
export interface Note {
  id: string
  title: string
  content: string
  author: string
  authorId: string
  imageUrls: string[]
  tags: string[]
  likeCount: number
  commentCount: number
  shareCount: number
  url: string
  contentHash: string
  platform: string
  createdAt: Date
  updatedAt: Date
  comments?: Comment[]
}

export interface Comment {
  id: string
  noteId: string
  content: string
  author: string
  authorId: string
  likeCount: number
  contentHash: string
  createdAt: Date
}

export interface Account {
  id: string
  username: string
  password: string
  cookies?: string
  proxy?: string
  status: 'active' | 'banned' | 'error'
  lastUsed?: Date
  createdAt: Date
}

export interface Task {
  id: string
  type: 'collect' | 'monitor' | 'group-control' | 'move' | 'publish'
  status: 'pending' | 'running' | 'completed' | 'failed'
  progress: number
  config: string
  result?: string
  error?: string
  createdAt: Date
  updatedAt: Date
}

// API 请求/响应类型
export interface CollectRequest {
  keywords: string[]
  maxCount: number
  includeComments: boolean
}

export interface CollectResponse {
  taskId: string
  status: 'started' | 'running' | 'completed' | 'failed'
  progress: number
  collectedCount: number
}

export interface MonitorRequest {
  noteIds: string[]
  interval: number // 监控间隔(分钟)
}

export interface MonitorStatus {
  isRunning: boolean
  monitoredNotes: number
  newCommentsCount: number
  lastCheckTime: string
}

export interface GroupControlRequest {
  accounts: AccountInfo[]
  targetNotes: string[]
  actions: ActionType[]
  schedule: ScheduleConfig
}

export interface AccountInfo {
  id: string
  username: string
  cookies: string
  proxy?: ProxyConfig
}

export interface ProxyConfig {
  host: string
  port: number
  username?: string
  password?: string
}

export type ActionType = 'like' | 'comment' | 'follow' | 'share'

export interface ScheduleConfig {
  startTime: string
  endTime: string
  interval: number // 操作间隔(秒)
  maxActions: number // 最大操作数
}

// 错误类型
export enum ErrorType {
  NETWORK_ERROR = 'NETWORK_ERROR',
  AUTH_ERROR = 'AUTH_ERROR',
  RATE_LIMIT = 'RATE_LIMIT',
  CAPTCHA_REQUIRED = 'CAPTCHA_REQUIRED',
  ACCOUNT_BANNED = 'ACCOUNT_BANNED',
  CONTENT_DUPLICATE = 'CONTENT_DUPLICATE',
  BROWSER_ERROR = 'BROWSER_ERROR'
}

export interface AppError {
  type: ErrorType
  message: string
  details?: any
  timestamp: Date
}

// Worker 消息类型
export interface WorkerMessage {
  type: 'progress' | 'completed' | 'error' | 'log'
  data: any
}

export interface WorkerConfig {
  type: string
  config: any
}