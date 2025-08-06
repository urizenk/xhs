import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/database';

// 获取所有账号
export async function GET(request: NextRequest) {
    try {
        const accounts = await prisma.account.findMany({
            orderBy: { createdAt: 'desc' }
        });

        // 不返回敏感信息如密码
        const safeAccounts = accounts.map(account => ({
            ...account,
            password: undefined
        }));

        return NextResponse.json({
            success: true,
            accounts: safeAccounts
        });

    } catch (error) {
        console.error('获取账号列表失败:', error);
        return NextResponse.json({
            success: false,
            error: '获取账号失败'
        }, { status: 500 });
    }
}

// 创建新账号
export async function POST(request: NextRequest) {
    try {
        const body = await request.json();
        const { username, password, cookies, proxy } = body;

        if (!username || !password) {
            return NextResponse.json({
                success: false,
                error: '用户名和密码不能为空'
            }, { status: 400 });
        }

        // 检查用户名是否已存在
        const existingAccount = await prisma.account.findUnique({
            where: { username }
        });

        if (existingAccount) {
            return NextResponse.json({
                success: false,
                error: '用户名已存在'
            }, { status: 400 });
        }

        const account = await prisma.account.create({
            data: {
                username,
                password, // 实际项目中应该加密
                cookies: cookies ? JSON.stringify(cookies) : null,
                proxy: proxy ? JSON.stringify(proxy) : null
            }
        });

        return NextResponse.json({
            success: true,
            account: {
                ...account,
                password: undefined
            }
        });

    } catch (error) {
        console.error('创建账号失败:', error);
        return NextResponse.json({
            success: false,
            error: '创建账号失败'
        }, { status: 500 });
    }
}