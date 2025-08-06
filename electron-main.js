const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;

let mainWindow;

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        minWidth: 1200,
        minHeight: 700,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            enableRemoteModule: false,
            preload: path.join(__dirname, 'preload.js')
        },
        icon: path.join(__dirname, 'assets/icon.png'),
        titleBarStyle: 'default',
        show: false,
        autoHideMenuBar: true // 隐藏菜单栏
    });

    // 开发环境加载localhost，生产环境加载打包后的文件
    if (isDev) {
        mainWindow.loadURL('http://localhost:3000/dashboard');
        mainWindow.webContents.openDevTools(); // 开发时打开开发者工具
    } else {
        mainWindow.loadFile(path.join(__dirname, 'out/dashboard.html'));
    }

    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
        console.log('小乔获客系统已启动');
    });

    mainWindow.on('closed', () => {
        mainWindow = null;
    });
}

// 应用准备就绪时创建窗口
app.whenReady().then(createWindow);

// 所有窗口关闭时退出应用 (macOS除外)
app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});

// IPC 通信处理
ipcMain.handle('get-app-version', () => {
    return app.getVersion();
});

ipcMain.handle('minimize-window', () => {
    if (mainWindow) {
        mainWindow.minimize();
    }
});

ipcMain.handle('maximize-window', () => {
    if (mainWindow) {
        if (mainWindow.isMaximized()) {
            mainWindow.restore();
        } else {
            mainWindow.maximize();
        }
    }
});

ipcMain.handle('close-window', () => {
    if (mainWindow) {
        mainWindow.close();
    }
});

// 处理小红书自动化相关的IPC
const { spawn } = require('child_process');
const fs = require('fs');

let runningProcesses = new Map();

ipcMain.handle('start-automation', async (event, config) => {
    try {
        console.log('启动自动化任务:', config);

        // 生成任务ID
        const taskId = Date.now().toString();

        // 创建配置文件
        const configPath = path.join(__dirname, 'script', `config_${taskId}.json`);
        fs.writeFileSync(configPath, JSON.stringify(config, null, 2));

        // 启动Python脚本
        const pythonProcess = spawn('python', [
            'xhs_cookie_automation.py',
            '--config', configPath,
            '--task-id', taskId
        ], {
            cwd: path.join(__dirname, 'script'),
            stdio: ['pipe', 'pipe', 'pipe']
        });

        runningProcesses.set(taskId, pythonProcess);

        // 处理输出
        pythonProcess.stdout.on('data', (data) => {
            const output = data.toString();
            console.log(`[${taskId}] ${output}`);

            // 发送进度更新到渲染进程
            if (mainWindow) {
                mainWindow.webContents.send('automation-progress', {
                    taskId,
                    output,
                    timestamp: new Date()
                });
            }
        });

        pythonProcess.stderr.on('data', (data) => {
            const error = data.toString();
            console.error(`[${taskId}] ERROR: ${error}`);

            if (mainWindow) {
                mainWindow.webContents.send('automation-error', {
                    taskId,
                    error,
                    timestamp: new Date()
                });
            }
        });

        pythonProcess.on('close', (code) => {
            runningProcesses.delete(taskId);

            // 清理配置文件
            try {
                fs.unlinkSync(configPath);
            } catch (e) {
                // 忽略清理错误
            }

            if (mainWindow) {
                mainWindow.webContents.send('automation-complete', {
                    taskId,
                    success: code === 0,
                    timestamp: new Date()
                });
            }
        });

        return { success: true, taskId, message: '任务已启动' };

    } catch (error) {
        console.error('启动自动化任务失败:', error);
        return { success: false, error: error.message };
    }
});

ipcMain.handle('stop-automation', async (event, taskId) => {
    try {
        if (taskId && runningProcesses.has(taskId)) {
            const process = runningProcesses.get(taskId);
            process.kill();
            runningProcesses.delete(taskId);
            return { success: true, message: `任务 ${taskId} 已停止` };
        } else {
            // 停止所有任务
            for (const [id, process] of runningProcesses.entries()) {
                process.kill();
            }
            runningProcesses.clear();
            return { success: true, message: '所有任务已停止' };
        }
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('get-automation-status', async (event) => {
    return {
        running: runningProcesses.size > 0,
        totalTasks: runningProcesses.size,
        runningTasks: Array.from(runningProcesses.keys())
    };
});

// 文件操作
const { dialog } = require('electron');

ipcMain.handle('select-directory', async () => {
    const result = await dialog.showOpenDialog(mainWindow, {
        properties: ['openDirectory']
    });
    return result.filePaths[0];
});

ipcMain.handle('read-file', async (event, filePath) => {
    try {
        const content = fs.readFileSync(filePath, 'utf8');
        return { success: true, content };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

ipcMain.handle('write-file', async (event, filePath, content) => {
    try {
        fs.writeFileSync(filePath, content, 'utf8');
        return { success: true };
    } catch (error) {
        return { success: false, error: error.message };
    }
});

// 系统通知
const { Notification } = require('electron');

ipcMain.handle('show-notification', async (event, title, body) => {
    if (Notification.isSupported()) {
        new Notification({ title, body }).show();
        return { success: true };
    }
    return { success: false, error: '系统不支持通知' };
});