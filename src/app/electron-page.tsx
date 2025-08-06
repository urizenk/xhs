'use client';

import React, { useState, useEffect } from 'react';
import {
    Play,
    Pause,
    Settings,
    Database,
    Monitor,
    Users,
    TrendingDown,
    FileText,
    HelpCircle,
    Calendar,
    Search,
    Plus,
    Edit,
    Trash2,
    Download,
    Upload
} from 'lucide-react';

interface TaskConfig {
    id: number;
    author: string;
    phone: string;
    content: string;
    status: string;
    platform: string;
    progress: number;
}

interface AutomationStats {
    totalTasks: number;
    completedTasks: number;
    runningTasks: number;
    errorTasks: number;
}

export default function ElectronPage() {
    const [activeTab, setActiveTab] = useState('collect');
    const [isRunning, setIsRunning] = useState(false);
    const [configs, setConfigs] = useState<TaskConfig[]>([
        { id: 1, author: 'Massive Dynamic', phone: 'xiaohongshu.com', content: '1000', status: '就绪', platform: '小红书', progress: 0 },
        { id: 2, author: 'Krusty Krab', phone: 'xiaohongshu.com', content: '1000', status: '就绪', platform: '小红书', progress: 0 },
        { id: 3, author: 'Plexcap', phone: 'xiaohongshu.com', content: '1000', status: '进行中', platform: '小红书', progress: 45 },
        { id: 4, author: 'Cybersyne Systems', phone: 'xiaohongshu.com', content: '1000', status: '进行中', platform: '小红书', progress: 78 },
        { id: 5, author: 'Sterling Cooper', phone: 'xiaohongshu.com', content: '1000', status: '就绪', platform: '小红书', progress: 0 },
    ]);

    const [stats, setStats] = useState<AutomationStats>({
        totalTasks: 5,
        completedTasks: 2,
        runningTasks: 2,
        errorTasks: 1
    });

    const [keywords, setKeywords] = useState('重庆旅游');
    const [startDate, setStartDate] = useState('');
    const [endDate, setEndDate] = useState('');
    const [excludeKeywords, setExcludeKeywords] = useState('');

    const menuItems = [
        { id: 'collect', label: '笔记采集', icon: Database },
        { id: 'monitor', label: '笔记监控', icon: Monitor },
        { id: 'group', label: '群控留痕', icon: Users },
        { id: 'compete', label: '竞降笔记', icon: TrendingDown },
        { id: 'original', label: '原创笔记', icon: FileText },
        { id: 'help', label: 'Help', icon: HelpCircle },
    ];

    const handleStart = async () => {
        setIsRunning(true);
        // 这里调用electron的IPC来启动Python脚本
        try {
            if (typeof window !== 'undefined' && (window as any).electronAPI) {
                const result = await (window as any).electronAPI.startAutomation({
                    keywords,
                    startDate,
                    endDate,
                    excludeKeywords,
                    configs
                });
                console.log('自动化启动结果:', result);
            }
        } catch (error) {
            console.error('启动失败:', error);
            setIsRunning(false);
        }
    };

    const handleStop = async () => {
        setIsRunning(false);
        try {
            if (typeof window !== 'undefined' && (window as any).electronAPI) {
                const result = await (window as any).electronAPI.stopAutomation();
                console.log('自动化停止结果:', result);
            }
        } catch (error) {
            console.error('停止失败:', error);
        }
    };

    const renderMainContent = () => {
        switch (activeTab) {
            case 'collect':
                return (
                    <div className="flex-1 flex flex-col">
                        {/* 顶部控制区 */}
                        <div className="bg-white border-b p-4">
                            <div className="flex items-center gap-4 mb-4">
                                <div className="flex items-center gap-2">
                                    <Search className="w-4 h-4 text-gray-500" />
                                    <input
                                        type="text"
                                        placeholder="笔记关键词"
                                        value={keywords}
                                        onChange={(e) => setKeywords(e.target.value)}
                                        className="border rounded px-3 py-2 w-48"
                                    />
                                </div>
                                <div className="flex items-center gap-2">
                                    <Calendar className="w-4 h-4 text-gray-500" />
                                    <input
                                        type="date"
                                        value={startDate}
                                        onChange={(e) => setStartDate(e.target.value)}
                                        className="border rounded px-3 py-2"
                                    />
                                    <span>至</span>
                                    <input
                                        type="date"
                                        value={endDate}
                                        onChange={(e) => setEndDate(e.target.value)}
                                        className="border rounded px-3 py-2"
                                    />
                                </div>
                                <input
                                    type="text"
                                    placeholder="不会关键词"
                                    value={excludeKeywords}
                                    onChange={(e) => setExcludeKeywords(e.target.value)}
                                    className="border rounded px-3 py-2 w-48"
                                />
                                <button
                                    onClick={isRunning ? handleStop : handleStart}
                                    className={`px-6 py-2 rounded text-white font-medium ${isRunning
                                            ? 'bg-red-500 hover:bg-red-600'
                                            : 'bg-green-500 hover:bg-green-600'
                                        }`}
                                >
                                    {isRunning ? (
                                        <>
                                            <Pause className="w-4 h-4 inline mr-2" />
                                            停止
                                        </>
                                    ) : (
                                        <>
                                            <Play className="w-4 h-4 inline mr-2" />
                                            开始
                                        </>
                                    )}
                                </button>
                            </div>

                            {/* 功能选项 */}
                            <div className="flex items-center gap-4 text-sm">
                                <label className="flex items-center gap-2">
                                    <input type="checkbox" defaultChecked />
                                    推荐页模式
                                </label>
                                <label className="flex items-center gap-2">
                                    <input type="checkbox" />
                                    搜索词模式
                                </label>
                                <label className="flex items-center gap-2">
                                    <input type="checkbox" />
                                    采集数据
                                </label>
                                <label className="flex items-center gap-2">
                                    <input type="checkbox" />
                                    添加详细页数据口
                                </label>
                                <label className="flex items-center gap-2">
                                    <input type="checkbox" />
                                    备份
                                </label>
                            </div>
                        </div>

                        {/* 配置列表 */}
                        <div className="flex-1 p-4">
                            <div className="bg-white rounded-lg border">
                                <div className="border-b p-4">
                                    <div className="flex justify-between items-center">
                                        <h3 className="font-medium">账号配置</h3>
                                        <div className="flex gap-2">
                                            <button className="px-3 py-1 text-sm border rounded hover:bg-gray-50">
                                                <Plus className="w-4 h-4 inline mr-1" />
                                                添加配置
                                            </button>
                                            <button className="px-3 py-1 text-sm border rounded hover:bg-gray-50">
                                                <Upload className="w-4 h-4 inline mr-1" />
                                                导入配置
                                            </button>
                                            <button className="px-3 py-1 text-sm border rounded hover:bg-gray-50">
                                                <Download className="w-4 h-4 inline mr-1" />
                                                导出配置
                                            </button>
                                        </div>
                                    </div>
                                </div>

                                <div className="overflow-x-auto">
                                    <table className="w-full">
                                        <thead className="bg-gray-50">
                                            <tr>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">
                                                    <input type="checkbox" />
                                                </th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">编号</th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">作者</th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">电话号码</th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">内容</th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">状态</th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">进度</th>
                                                <th className="p-3 text-left text-sm font-medium text-gray-500">操作</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {configs.map((config, index) => (
                                                <tr key={config.id} className="border-b hover:bg-gray-50">
                                                    <td className="p-3">
                                                        <input type="checkbox" />
                                                    </td>
                                                    <td className="p-3 text-sm">{index + 1}</td>
                                                    <td className="p-3 text-sm">{config.author}</td>
                                                    <td className="p-3 text-sm">{config.phone}</td>
                                                    <td className="p-3 text-sm">{config.content}</td>
                                                    <td className="p-3">
                                                        <span className={`px-2 py-1 text-xs rounded ${config.status === '就绪' ? 'bg-gray-100 text-gray-800' :
                                                                config.status === '进行中' ? 'bg-blue-100 text-blue-800' :
                                                                    'bg-green-100 text-green-800'
                                                            }`}>
                                                            {config.status}
                                                        </span>
                                                    </td>
                                                    <td className="p-3">
                                                        <div className="w-24 bg-gray-200 rounded-full h-2">
                                                            <div
                                                                className="bg-blue-500 h-2 rounded-full transition-all"
                                                                style={{ width: `${config.progress}%` }}
                                                            ></div>
                                                        </div>
                                                    </td>
                                                    <td className="p-3">
                                                        <div className="flex gap-1">
                                                            <button className="p-1 text-gray-500 hover:text-blue-500">
                                                                <Edit className="w-4 h-4" />
                                                            </button>
                                                            <button className="p-1 text-gray-500 hover:text-red-500">
                                                                <Trash2 className="w-4 h-4" />
                                                            </button>
                                                        </div>
                                                    </td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            </div>

                            {/* 统计信息 */}
                            <div className="grid grid-cols-4 gap-4 mt-6">
                                <div className="bg-white p-4 rounded-lg border">
                                    <div className="text-2xl font-bold text-blue-600">{stats.totalTasks}</div>
                                    <div className="text-sm text-gray-500">总任务数</div>
                                </div>
                                <div className="bg-white p-4 rounded-lg border">
                                    <div className="text-2xl font-bold text-green-600">{stats.completedTasks}</div>
                                    <div className="text-sm text-gray-500">已完成</div>
                                </div>
                                <div className="bg-white p-4 rounded-lg border">
                                    <div className="text-2xl font-bold text-orange-600">{stats.runningTasks}</div>
                                    <div className="text-sm text-gray-500">进行中</div>
                                </div>
                                <div className="bg-white p-4 rounded-lg border">
                                    <div className="text-2xl font-bold text-red-600">{stats.errorTasks}</div>
                                    <div className="text-sm text-gray-500">错误</div>
                                </div>
                            </div>
                        </div>
                    </div>
                );

            default:
                return (
                    <div className="flex-1 flex items-center justify-center">
                        <div className="text-center">
                            <div className="text-6xl mb-4">🚧</div>
                            <h2 className="text-xl font-medium text-gray-600 mb-2">功能开发中</h2>
                            <p className="text-gray-500">该功能正在开发中，敬请期待</p>
                        </div>
                    </div>
                );
        }
    };

    return (
        <div className="h-screen flex bg-gray-100">
            {/* 左侧导航 */}
            <div className="w-64 bg-white border-r flex flex-col">
                <div className="p-4 border-b">
                    <div className="flex items-center gap-2">
                        <div className="w-8 h-8 bg-red-500 rounded flex items-center justify-center">
                            <span className="text-white font-bold text-sm">小</span>
                        </div>
                        <span className="font-bold text-lg">小乔获客系统</span>
                    </div>
                </div>

                <nav className="flex-1 p-4">
                    {menuItems.map((item) => {
                        const Icon = item.icon;
                        return (
                            <button
                                key={item.id}
                                onClick={() => setActiveTab(item.id)}
                                className={`w-full flex items-center gap-3 px-3 py-2 mb-2 rounded-lg text-left transition-colors ${activeTab === item.id
                                        ? 'bg-purple-100 text-purple-700 font-medium'
                                        : 'text-gray-600 hover:bg-gray-100'
                                    }`}
                            >
                                <Icon className="w-5 h-5" />
                                {item.label}
                            </button>
                        );
                    })}
                </nav>

                <div className="p-4 border-t">
                    <div className="text-xs text-gray-500">
                        卡密兑换/年卡会员
                        <br />
                        到期时间：2025-07-08
                    </div>
                </div>
            </div>

            {/* 主内容区域 */}
            {renderMainContent()}
        </div>
    );
}