import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/database';
import { pythonBridge } from '@/lib/python-bridge';

export async function POST(request: NextRequest) {
    try {
        const body = await request.json();
        const { keywords, dateRange, excludeKeywords, accounts, mode } = body;

        // 创建任务记录
        const task = await prisma.task.create({
            data: {
                type: 'collect',
                status: 'pending',
                config: JSON.stringify({
                    keywords,
                    dateRange,
                    excludeKeywords,
                    accounts,
                    mode
                })
            }
        });

        // 监听Python脚本事件
        pythonBridge.on('progressUpdate', async (data) => {
            if (data.taskId === task.id) {
                await prisma.task.update({
                    where: { id: task.id },
                    data: { progress: data.progress }
                });
            }
        });

        pythonBridge.on('completed', async (data) => {
            if (data.taskId === task.id) {
                await prisma.task.update({
                    where: { id: task.id },
                    data: {
                        status: data.result.success ? 'completed' : 'failed',
                        progress: data.result.success ? 100 : 0,
                        result: JSON.stringify(data.result)
                    }
                });
            }
        });

        pythonBridge.on('error', async (data) => {
            if (data.taskId === task.id) {
                await prisma.task.update({
                    where: { id: task.id },
                    data: {
                        status: 'failed',
                        error: data.error
                    }
                });
            }
        });

        // 启动Python脚本
        try {
            await pythonBridge.startXHSAutomation({
                keywords,
                startDate: dateRange?.[0],
                endDate: dateRange?.[1],
                excludeKeywords,
                accounts,
                mode
            }, task.id);

            // 更新任务状态为运行中
            await prisma.task.update({
                where: { id: task.id },
                data: { status: 'running' }
            });

        } catch (scriptError) {
            // 如果脚本启动失败，更新任务状态
            await prisma.task.update({
                where: { id: task.id },
                data: {
                    status: 'failed',
                    error: scriptError instanceof Error ? scriptError.message : '脚本启动失败'
                }
            });
            throw scriptError;
        }

        return NextResponse.json({
            success: true,
            taskId: task.id,
            message: '自动化任务已启动'
        });

    } catch (error) {
        console.error('启动自动化任务失败:', error);
        return NextResponse.json({
            success: false,
            error: error instanceof Error ? error.message : '启动失败'
        }, { status: 500 });
    }
}