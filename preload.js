const { contextBridge, ipcRenderer } = require('electron');

// 安全地暴露API给渲染进程
contextBridge.exposeInMainWorld('electronAPI', {
    // 应用控制
    getAppVersion: () => ipcRenderer.invoke('get-app-version'),
    minimizeWindow: () => ipcRenderer.invoke('minimize-window'),
    maximizeWindow: () => ipcRenderer.invoke('maximize-window'),
    closeWindow: () => ipcRenderer.invoke('close-window'),

    // 小红书自动化API
    startAutomation: (config) => ipcRenderer.invoke('start-automation', config),
    stopAutomation: () => ipcRenderer.invoke('stop-automation'),
    getAutomationStatus: () => ipcRenderer.invoke('get-automation-status'),

    // 文件操作
    selectDirectory: () => ipcRenderer.invoke('select-directory'),
    readFile: (filePath) => ipcRenderer.invoke('read-file', filePath),
    writeFile: (filePath, content) => ipcRenderer.invoke('write-file', filePath, content),

    // 系统通知
    showNotification: (title, body) => ipcRenderer.invoke('show-notification', title, body),

    // 事件监听
    onAutomationProgress: (callback) => {
        ipcRenderer.on('automation-progress', callback);
    },
    onAutomationComplete: (callback) => {
        ipcRenderer.on('automation-complete', callback);
    },
    onAutomationError: (callback) => {
        ipcRenderer.on('automation-error', callback);
    },

    // 移除事件监听
    removeAllListeners: (channel) => {
        ipcRenderer.removeAllListeners(channel);
    }
});

// 监听DOM加载完成
window.addEventListener('DOMContentLoaded', () => {
    console.log('小乔获客系统 Electron 预加载完成');
});