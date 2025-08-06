import { PrismaClient } from '@prisma/client'

declare global {
  var prisma: PrismaClient | undefined
}

export const prisma = globalThis.prisma || new PrismaClient()

if (process.env.NODE_ENV !== 'production') {
  globalThis.prisma = prisma
}

// 数据库连接测试
export async function testDatabaseConnection() {
  try {
    await prisma.$connect()
    console.log('✅ 数据库连接成功')
    return true
  } catch (error) {
    console.error('❌ 数据库连接失败:', error)
    return false
  }
}

// 优雅关闭数据库连接
export async function closeDatabaseConnection() {
  await prisma.$disconnect()
}

// 数据库初始化
export async function initializeDatabase() {
  try {
    // 测试连接
    await testDatabaseConnection()
    
    // 这里可以添加初始数据
    console.log('📊 数据库初始化完成')
  } catch (error) {
    console.error('❌ 数据库初始化失败:', error)
    throw error
  }
}