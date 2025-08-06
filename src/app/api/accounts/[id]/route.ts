import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/database';

// 更新账号
export async function PUT(
    request: NextRequest,
    { params }: { params: { id: string } }
) {
    try {
        const { id } = params;
        const body = await request.json();
        const { username, password, cookies, proxy, status } = body;

        const account = await prisma.account.update({
            where: { id },
            data: {
                ...(username && { username }),
                ...(password && { password }),
                ...(cookies && { cookies: JSON.stringify(cookies) }),
                ...(proxy && { proxy: JSON.stringify(proxy) }),
                ...(status && { status })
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
        console.error('更新账号失败:', error);
        return NextResponse.json({
            success: false,
            error: '更新账号失败'
        }, { status: 500 });
    }
}

// 删除账号
export async function DELETE(
    request: NextRequest,
    { params }: { params: { id: string } }
) {
    try {
        const { id } = params;

        await prisma.account.delete({
            where: { id }
        });

        return NextResponse.json({
            success: true,
            message: '账号已删除'
        });

    } catch (error) {
        console.error('删除账号失败:', error);
        return NextResponse.json({
            success: false,
            error: '删除账号失败'
        }, { status: 500 });
    }
}

// 获取单个账号
export async function GET(
    request: NextRequest,
    { params }: { params: { id: string } }
) {
    try {
        const { id } = params;

        const account = await prisma.account.findUnique({
            where: { id }
        });

        if (!account) {
            return NextResponse.json({
                success: false,
                error: '账号不存在'
            }, { status: 404 });
        }

        return NextResponse.json({
            success: true,
            account: {
                ...account,
                password: undefined
            }
        });

    } catch (error) {
        console.error('获取账号失败:', error);
        return NextResponse.json({
            success: false,
            error: '获取账号失败'
        }, { status: 500 });
    }
}