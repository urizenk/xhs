import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/database';

// 全局存储进程引用
const runningProcesses = new Map<string, any>();

export async function POST(request: NextRequest) {
    try {
        const body = await request.json();
        const { taskId } = body;

        if (taskId && runningProcesses.has(taskId)) {
            // 停止特定任务
            const process = runningProcesses.get(taskId);
            process.kill();
            runningProcesses.delete(taskId);

            await prisma.task.update({
                where: { id: taskId },
                data: { status: 'failed', error: '用户手动停止' }
            });

            return NextResponse.json({
                success: true,
                message: `任务 ${taskId} 已停止`
            });
        } else {
            // 停止所有正在运行的任务
            for (const [id, process] of runningProcesses.entries()) {
                process.kill();
                await prisma.task.update({
                    where: { id },
                    data: { status: 'failed', error: '用户手动停止所有任务' }
                });
            }
            runningProcesses.clear();

            return NextResponse.json({
                success: true,
                message: '所有任务已停止'
            });
        }

    } catch (error) {
        console.error('停止自动化任务失败:', error);
        return NextResponse.json({
            success: false,
            error: '停止失败'
        }, { status: 500 });
    }
}