import { spawn, ChildProcess } from 'child_process';
import path from 'path';
import { EventEmitter } from 'events';

export interface PythonScriptConfig {
    keywords?: string;
    startDate?: string;
    endDate?: string;
    excludeKeywords?: string;
    accounts?: any[];
    mode?: 'recommend' | 'search' | 'both';
}

export interface PythonScriptResult {
    success: boolean;
    data?: any;
    error?: string;
    logs?: string[];
}

export class PythonBridge extends EventEmitter {
    private processes: Map<string, ChildProcess> = new Map();
    private scriptPath: string;

    constructor() {
        super();
        this.scriptPath = path.join(process.cwd(), 'script');
    }

    /**
     * 启动小红书自动化脚本
     */
    async startXHSAutomation(config: PythonScriptConfig, taskId: string): Promise<PythonScriptResult> {
        return new Promise((resolve, reject) => {
            try {
                // 创建配置文件
                const configPath = path.join(this.scriptPath, `config_${taskId}.json`);
                require('fs').writeFileSync(configPath, JSON.stringify(config, null, 2));

                // 启动Python脚本
                const pythonProcess = spawn('python', [
                    'xhs_cookie_automation.py',
                    '--config', configPath,
                    '--task-id', taskId
                ], {
                    cwd: this.scriptPath,
                    stdio: ['pipe', 'pipe', 'pipe']
                });

                this.processes.set(taskId, pythonProcess);
                const logs: string[] = [];

                // 处理标准输出
                pythonProcess.stdout.on('data', (data) => {
                    const output = data.toString().trim();
                    logs.push(output);

                    // 发送进度更新事件
                    this.emit('progress', {
                        taskId,
                        output,
                        timestamp: new Date()
                    });

                    // 解析特定的输出格式
                    if (output.includes('✅') || output.includes('❌')) {
                        console.log(`[${taskId}] ${output}`);
                    }

                    // 解析进度信息
                    const progressMatch = output.match(/进度:\s*(\d+)%/);
                    if (progressMatch) {
                        const progress = parseInt(progressMatch[1]);
                        this.emit('progressUpdate', {
                            taskId,
                            progress,
                            timestamp: new Date()
                        });
                    }
                });

                // 处理错误输出
                pythonProcess.stderr.on('data', (data) => {
                    const error = data.toString().trim();
                    logs.push(`ERROR: ${error}`);
                    console.error(`[${taskId}] ERROR:`, error);

                    this.emit('error', {
                        taskId,
                        error,
                        timestamp: new Date()
                    });
                });

                // 处理进程结束
                pythonProcess.on('close', (code) => {
                    this.processes.delete(taskId);

                    // 清理配置文件
                    try {
                        require('fs').unlinkSync(configPath);
                    } catch (e) {
                        // 忽略清理错误
                    }

                    const result: PythonScriptResult = {
                        success: code === 0,
                        logs,
                        ...(code !== 0 && { error: `进程退出码: ${code}` })
                    };

                    this.emit('completed', {
                        taskId,
                        result,
                        timestamp: new Date()
                    });

                    if (code === 0) {
                        resolve(result);
                    } else {
                        reject(new Error(`Python脚本执行失败，退出码: ${code}`));
                    }
                });

                // 处理进程错误
                pythonProcess.on('error', (error) => {
                    this.processes.delete(taskId);

                    this.emit('error', {
                        taskId,
                        error: error.message,
                        timestamp: new Date()
                    });

                    reject(error);
                });

                // 设置超时（可选）
                setTimeout(() => {
                    if (this.processes.has(taskId)) {
                        this.stopScript(taskId);
                        reject(new Error('脚本执行超时'));
                    }
                }, 30 * 60 * 1000); // 30分钟超时

            } catch (error) {
                reject(error);
            }
        });
    }

    /**
     * 停止指定的脚本
     */
    stopScript(taskId: string): boolean {
        const process = this.processes.get(taskId);
        if (process) {
            process.kill('SIGTERM');
            this.processes.delete(taskId);

            this.emit('stopped', {
                taskId,
                timestamp: new Date()
            });

            return true;
        }
        return false;
    }

    /**
     * 停止所有运行中的脚本
     */
    stopAllScripts(): number {
        let count = 0;
        for (const [taskId, process] of this.processes.entries()) {
            process.kill('SIGTERM');
            count++;
        }
        this.processes.clear();

        this.emit('allStopped', {
            count,
            timestamp: new Date()
        });

        return count;
    }

    /**
     * 获取运行中的任务列表
     */
    getRunningTasks(): string[] {
        return Array.from(this.processes.keys());
    }

    /**
     * 检查任务是否正在运行
     */
    isTaskRunning(taskId: string): boolean {
        return this.processes.has(taskId);
    }

    /**
     * 测试BitBrowser连接
     */
    async testBitBrowserConnection(): Promise<PythonScriptResult> {
        return new Promise((resolve, reject) => {
            const pythonProcess = spawn('python', [
                'test_api_connection.py'
            ], {
                cwd: this.scriptPath,
                stdio: ['pipe', 'pipe', 'pipe']
            });

            let output = '';
            let error = '';

            pythonProcess.stdout.on('data', (data) => {
                output += data.toString();
            });

            pythonProcess.stderr.on('data', (data) => {
                error += data.toString();
            });

            pythonProcess.on('close', (code) => {
                if (code === 0) {
                    resolve({
                        success: true,
                        data: { output },
                        logs: [output]
                    });
                } else {
                    resolve({
                        success: false,
                        error: error || `进程退出码: ${code}`,
                        logs: [output, error]
                    });
                }
            });

            pythonProcess.on('error', (err) => {
                reject(err);
            });
        });
    }
}

// 单例实例
export const pythonBridge = new PythonBridge();