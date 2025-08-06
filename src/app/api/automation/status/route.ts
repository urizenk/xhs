import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/database';

export async function GET(request: NextRequest) {
    try {
        // 获取所有任务状态
        const tasks = await prisma.task.findMany({
            orderBy: { createdAt: 'desc' },
            take: 10
        });

        // 统计信息
        const stats = {
            total: tasks.length,
            pending: tasks.filter(t => t.status === 'pending').length,
            running: tasks.filter(t => t.status === 'running').length,
            completed: tasks.filter(t => t.status === 'completed').length,
            failed: tasks.filter(t => t.status === 'failed').length
        };

        // 获取当前运行的任务
        const runningTasks = tasks.filter(t => t.status === 'running');

        return NextResponse.json({
            success: true,
            stats,
            tasks,
            runningTasks,
            isRunning: runningTasks.length > 0
        });

    } catch (error) {
        console.error('获取自动化状态失败:', error);
        return NextResponse.json({
            success: false,
            error: '获取状态失败'
        }, { status: 500 });
    }
}

export async function POST(request: NextRequest) {
    try {
        const body = await request.json();
        const { taskId } = body;

        if (taskId) {
            // 获取特定任务状态
            const task = await prisma.task.findUnique({
                where: { id: taskId }
            });

            if (!task) {
                return NextResponse.json({
                    success: false,
                    error: '任务不存在'
                }, { status: 404 });
            }

            return NextResponse.json({
                success: true,
                task
            });
        }

        return NextResponse.json({
            success: false,
            error: '缺少任务ID'
        }, { status: 400 });

    } catch (error) {
        console.error('获取任务状态失败:', error);
        return NextResponse.json({
            success: false,
            error: '获取状态失败'
        }, { status: 500 });
    }
}