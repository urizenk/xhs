'use client';

import React, { useState, useEffect } from 'react';
import { Menu, Card, Table, Button, Space, Form, Input, DatePicker, Checkbox, Progress, Tag, message, Modal } from 'antd';
import {
    DatabaseOutlined,
    MonitorOutlined,
    TeamOutlined,
    LineChartOutlined,
    EditOutlined,
    QuestionCircleOutlined,
    PlayCircleOutlined,
    PauseCircleOutlined,
    PlusOutlined,
    UploadOutlined,
    DownloadOutlined,
    SettingOutlined,
    UserOutlined
} from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';

const { RangePicker } = DatePicker;

interface AccountConfig {
    key: string;
    id: number;
    author: string;
    phone: string;
    content: string;
    status: 'ready' | 'running' | 'completed' | 'error';
    progress: number;
}

interface Stats {
    total: number;
    completed: number;
    running: number;
    error: number;
}

export default function DashboardPage() {
    const [selectedKeys, setSelectedKeys] = useState<string[]>(['collect']);
    const [isRunning, setIsRunning] = useState(false);
    const [collapsed, setCollapsed] = useState(false);
    const [form] = Form.useForm();
    const [accounts, setAccounts] = useState<AccountConfig[]>([
        {
            key: '1',
            id: 1,
            author: 'Massive Dynamic',
            phone: 'xiaohongshu.com',
            content: '100',
            status: 'ready',
            progress: 0
        }
    ]);

    const [stats, setStats] = useState<Stats>({
        total: 0,
        completed: 0,
        running: 0,
        error: 0
    });

    const menuItems = [
        {
            key: 'collect',
            icon: <DatabaseOutlined className="text-lg" />,
            label: '笔记采集',
        },
        {
            key: 'monitor',
            icon: <MonitorOutlined className="text-lg" />,
            label: '笔记监控',
        },
        {
            key: 'control',
            icon: <TeamOutlined className="text-lg" />,
            label: '群控留痕',
        },
        {
            key: 'compete',
            icon: <LineChartOutlined className="text-lg" />,
            label: '竞降笔记',
        },
        {
            key: 'original',
            icon: <EditOutlined className="text-lg" />,
            label: '原创笔记',
        },
        {
            key: 'help',
            icon: <QuestionCircleOutlined className="text-lg" />,
            label: 'Help',
        }
    ];

    const columns: ColumnsType<AccountConfig> = [
        {
            title: '选择',
            dataIndex: 'select',
            width: 60,
            render: () => <Checkbox />,
        },
        {
            title: '编号',
            dataIndex: 'id',
            width: 80,
        },
        {
            title: '作者',
            dataIndex: 'author',
            width: 150,
            render: (text) => (
                <div className="flex items-center gap-2">
                    <UserOutlined className="text-gray-400" />
                    <span className="font-medium">{text}</span>
                </div>
            ),
        },
        {
            title: '电话号码',
            dataIndex: 'phone',
            width: 180,
        },
        {
            title: '内容',
            dataIndex: 'content',
            width: 100,
        },
        {
            title: '状态',
            dataIndex: 'status',
            width: 100,
            render: (status: string) => {
                const statusMap = {
                    ready: { color: 'blue', text: '就绪' },
                    running: { color: 'orange', text: '进行中' },
                    completed: { color: 'green', text: '已完成' },
                    error: { color: 'red', text: '错误' }
                };
                const config = statusMap[status as keyof typeof statusMap];
                return <Tag color={config.color}>{config.text}</Tag>;
            },
        },
        {
            title: '进度',
            dataIndex: 'progress',
            width: 120,
            render: (progress: number) => (
                <Progress percent={progress} size="small" />
            ),
        },
        {
            title: '操作',
            key: 'action',
            width: 100,
            render: () => (
                <Space size="small">
                    <Button
                        type="link"
                        size="small"
                        icon={<EditOutlined />}
                        className="p-0 h-auto"
                    >
                        编辑
                    </Button>
                    <Button
                        type="link"
                        size="small"
                        icon={<SettingOutlined />}
                        className="p-0 h-auto"
                    >
                        配置
                    </Button>
                </Space>
            ),
        },
    ];

    const handleStart = async () => {
        try {
            setIsRunning(true);

            // 获取表单数据
            const formData = await form.getFieldsValue();

            // 检查是否在Electron环境中
            if (typeof window !== 'undefined' && (window as any).electronAPI) {
                // 使用Electron API
                const result = await (window as any).electronAPI.startAutomation({
                    keywords: formData.keywords,
                    dateRange: formData.dateRange,
                    excludeKeywords: formData.excludeKeywords,
                    accounts: accounts.filter(account => account.status !== 'error'),
                    mode: 'both'
                });

                if (result.success) {
                    message.success('任务已启动');
                    // 监听Electron事件
                    setupElectronListeners();
                } else {
                    throw new Error(result.error || '启动失败');
                }
            } else {
                // 使用Web API
                const response = await fetch('/api/automation/start', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        keywords: formData.keywords,
                        dateRange: formData.dateRange,
                        excludeKeywords: formData.excludeKeywords,
                        accounts: accounts.filter(account => account.status !== 'error'),
                        mode: 'both'
                    }),
                });

                const result = await response.json();

                if (result.success) {
                    message.success('任务已启动');
                    startStatusPolling();
                } else {
                    throw new Error(result.error || '启动失败');
                }
            }

        } catch (error) {
            message.error(error instanceof Error ? error.message : '启动失败');
            setIsRunning(false);
        }
    };

    const handleStop = async () => {
        try {
            // 检查是否在Electron环境中
            if (typeof window !== 'undefined' && (window as any).electronAPI) {
                // 使用Electron API
                const result = await (window as any).electronAPI.stopAutomation();

                if (result.success) {
                    setIsRunning(false);
                    message.success('任务已停止');
                } else {
                    throw new Error(result.error || '停止失败');
                }
            } else {
                // 使用Web API
                const response = await fetch('/api/automation/stop', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({}),
                });

                const result = await response.json();

                if (result.success) {
                    setIsRunning(false);
                    message.success('任务已停止');
                    stopStatusPolling();
                } else {
                    throw new Error(result.error || '停止失败');
                }
            }
        } catch (error) {
            message.error(error instanceof Error ? error.message : '停止失败');
        }
    };

    // 状态轮询
    const [statusPollingInterval, setStatusPollingInterval] = useState<NodeJS.Timeout | null>(null);

    const startStatusPolling = () => {
        if (statusPollingInterval) return;

        const interval = setInterval(async () => {
            try {
                const response = await fetch('/api/automation/status');
                const data = await response.json();

                if (data.success) {
                    setStats(data.stats);
                    // 更新账号状态
                    setAccounts(prev => prev.map(account => ({
                        ...account,
                        status: data.accounts?.[account.id]?.status || account.status,
                        progress: data.accounts?.[account.id]?.progress || account.progress
                    })));
                }
            } catch (error) {
                console.error('状态轮询失败:', error);
            }
        }, 2000);

        setStatusPollingInterval(interval);
    };

    const stopStatusPolling = () => {
        if (statusPollingInterval) {
            clearInterval(statusPollingInterval);
            setStatusPollingInterval(null);
        }
    };

    // Electron事件监听器
    const setupElectronListeners = () => {
        if (typeof window !== 'undefined' && (window as any).electronAPI) {
            const electronAPI = (window as any).electronAPI;

            // 监听进度更新
            electronAPI.onAutomationProgress((event: any, data: any) => {
                console.log('自动化进度:', data);
                // 可以在这里更新UI显示进度
            });

            // 监听任务完成
            electronAPI.onAutomationComplete((event: any, data: any) => {
                console.log('自动化完成:', data);
                setIsRunning(false);
                message.success(data.success ? '任务完成' : '任务失败');
            });

            // 监听错误
            electronAPI.onAutomationError((event: any, data: any) => {
                console.error('自动化错误:', data);
                message.error(`错误: ${data.error}`);
            });
        }
    };

    // 组件卸载时清理轮询和事件监听
    useEffect(() => {
        return () => {
            stopStatusPolling();
            // 清理Electron事件监听
            if (typeof window !== 'undefined' && (window as any).electronAPI) {
                const electronAPI = (window as any).electronAPI;
                electronAPI.removeAllListeners('automation-progress');
                electronAPI.removeAllListeners('automation-complete');
                electronAPI.removeAllListeners('automation-error');
            }
        };
    }, [statusPollingInterval]);

    const renderContent = () => {
        switch (selectedKeys[0]) {
            case 'collect':
                return (
                    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
                        {/* 顶部控制区 */}
                        <div className="bg-white border-b shadow-sm">
                            <div className="max-w-7xl mx-auto px-6 py-4">
                                <Form form={form} layout="inline" className="space-x-4">
                                    <Form.Item name="keywords" label={<span className="font-medium text-gray-700">笔记关键词</span>}>
                                        <Input
                                            placeholder="重庆旅游"
                                            className="w-48 rounded-lg border-gray-300 focus:border-blue-500 focus:ring-2 focus:ring-blue-200"
                                        />
                                    </Form.Item>
                                    <Form.Item name="dateRange" label={<span className="font-medium text-gray-700">时间范围</span>}>
                                        <RangePicker className="rounded-lg border-gray-300 focus:border-blue-500" />
                                    </Form.Item>
                                    <Form.Item name="excludeKeywords" label={<span className="font-medium text-gray-700">排除关键词</span>}>
                                        <Input
                                            placeholder="输入排除的关键词"
                                            className="w-48 rounded-lg border-gray-300 focus:border-blue-500 focus:ring-2 focus:ring-blue-200"
                                        />
                                    </Form.Item>
                                    <Form.Item>
                                        <Button
                                            type="primary"
                                            size="large"
                                            icon={isRunning ? <PauseCircleOutlined /> : <PlayCircleOutlined />}
                                            onClick={isRunning ? handleStop : handleStart}
                                            className={`rounded-lg px-8 font-medium transition-all duration-200 ${isRunning
                                                    ? 'bg-red-500 hover:bg-red-600 border-red-500 shadow-red-200'
                                                    : 'bg-green-500 hover:bg-green-600 border-green-500 shadow-green-200'
                                                } shadow-lg hover:shadow-xl`}
                                        >
                                            {isRunning ? '停止任务' : '开始任务'}
                                        </Button>
                                    </Form.Item>
                                </Form>
                            </div>
                        </div>

                        <div className="max-w-7xl mx-auto px-6 py-6 space-y-6">
                            {/* 工作模式选择 */}
                            <Card className="rounded-xl border-0 shadow-md bg-white/80 backdrop-blur">
                                <div className="flex flex-wrap gap-6">
                                    <Checkbox defaultChecked className="text-gray-700 font-medium">
                                        <span className="ml-2">推荐页模式</span>
                                    </Checkbox>
                                    <Checkbox className="text-gray-700 font-medium">
                                        <span className="ml-2">搜索词模式</span>
                                    </Checkbox>
                                    <Checkbox className="text-gray-700 font-medium">
                                        <span className="ml-2">采集数据</span>
                                    </Checkbox>
                                    <Checkbox className="text-gray-700 font-medium">
                                        <span className="ml-2">添加详细页数据</span>
                                    </Checkbox>
                                    <Checkbox className="text-gray-700 font-medium">
                                        <span className="ml-2">备份</span>
                                    </Checkbox>
                                </div>
                            </Card>

                            {/* 统计信息面板 */}
                            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                                <Card className="rounded-xl border-0 shadow-md bg-gradient-to-r from-blue-500 to-blue-600 text-white">
                                    <div className="text-center">
                                        <div className="text-3xl font-bold mb-2">{stats.total}</div>
                                        <div className="text-blue-100">总任务数</div>
                                    </div>
                                </Card>
                                <Card className="rounded-xl border-0 shadow-md bg-gradient-to-r from-green-500 to-green-600 text-white">
                                    <div className="text-center">
                                        <div className="text-3xl font-bold mb-2">{stats.completed}</div>
                                        <div className="text-green-100">已完成</div>
                                    </div>
                                </Card>
                                <Card className="rounded-xl border-0 shadow-md bg-gradient-to-r from-orange-500 to-orange-600 text-white">
                                    <div className="text-center">
                                        <div className="text-3xl font-bold mb-2">{stats.running}</div>
                                        <div className="text-orange-100">进行中</div>
                                    </div>
                                </Card>
                                <Card className="rounded-xl border-0 shadow-md bg-gradient-to-r from-red-500 to-red-600 text-white">
                                    <div className="text-center">
                                        <div className="text-3xl font-bold mb-2">{stats.error}</div>
                                        <div className="text-red-100">错误</div>
                                    </div>
                                </Card>
                            </div>

                            {/* 账号配置表格 */}
                            <Card
                                title={
                                    <div className="flex items-center gap-2">
                                        <UserOutlined className="text-blue-500" />
                                        <span className="text-lg font-semibold text-gray-800">账号配置</span>
                                    </div>
                                }
                                extra={
                                    <Space>
                                        <Button
                                            icon={<PlusOutlined />}
                                            type="primary"
                                            className="rounded-lg bg-blue-500 hover:bg-blue-600 border-blue-500"
                                        >
                                            添加配置
                                        </Button>
                                        <Button
                                            icon={<UploadOutlined />}
                                            className="rounded-lg border-gray-300 hover:border-blue-500 hover:text-blue-500"
                                        >
                                            导入配置
                                        </Button>
                                        <Button
                                            icon={<DownloadOutlined />}
                                            className="rounded-lg border-gray-300 hover:border-green-500 hover:text-green-500"
                                        >
                                            导出配置
                                        </Button>
                                    </Space>
                                }
                                className="rounded-xl border-0 shadow-md bg-white/80 backdrop-blur"
                            >
                                <Table
                                    columns={columns}
                                    dataSource={accounts}
                                    pagination={false}
                                    size="middle"
                                    scroll={{ x: 800 }}
                                    className="rounded-lg overflow-hidden"
                                    rowClassName="hover:bg-blue-50 transition-colors duration-200"
                                />
                            </Card>
                        </div>
                    </div>
                );

            default:
                return (
                    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 flex items-center justify-center">
                        <div className="text-center p-12">
                            <div className="text-8xl mb-6">🚧</div>
                            <h2 className="text-2xl font-bold text-gray-700 mb-4">功能开发中</h2>
                            <p className="text-gray-500 text-lg">该功能正在开发中，敬请期待</p>
                        </div>
                    </div>
                );
        }
    };

    return (
        <div className="flex h-screen bg-gray-100">
            {/* 左侧导航栏 */}
            <div className={`${collapsed ? 'w-20' : 'w-64'} bg-white shadow-lg transition-all duration-300 flex flex-col`}>
                {/* Logo区域 */}
                <div className="p-6 border-b border-gray-200">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-gradient-to-r from-red-500 to-pink-500 rounded-lg flex items-center justify-center shadow-lg">
                            <span className="text-white font-bold text-lg">小</span>
                        </div>
                        {!collapsed && (
                            <div>
                                <h1 className="font-bold text-xl text-gray-800">小乔获客系统</h1>
                                <p className="text-sm text-gray-500">AI营销助手</p>
                            </div>
                        )}
                    </div>
                </div>

                {/* 导航菜单 */}
                <div className="flex-1 py-4">
                    <Menu
                        mode="inline"
                        selectedKeys={selectedKeys}
                        onSelect={({ selectedKeys }) => setSelectedKeys(selectedKeys as string[])}
                        items={menuItems.map(item => ({
                            ...item,
                            className: 'mx-3 mb-2 rounded-lg hover:bg-blue-50 transition-colors duration-200'
                        }))}
                        className="border-none bg-transparent"
                    />
                </div>

                {/* 底部信息 */}
                {!collapsed && (
                    <div className="p-6 border-t border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50">
                        <div className="text-sm">
                            <div className="flex items-center gap-2 mb-2">
                                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                                <span className="font-medium text-gray-700">卡密兑换/年卡会员</span>
                            </div>
                            <div className="text-gray-500">
                                到期时间：<span className="text-blue-600 font-medium">2025-07-08</span>
                            </div>
                        </div>
                    </div>
                )}

                {/* 折叠按钮 */}
                <button
                    onClick={() => setCollapsed(!collapsed)}
                    className="absolute -right-3 top-20 w-6 h-6 bg-white border border-gray-300 rounded-full flex items-center justify-center shadow-md hover:shadow-lg transition-all duration-200"
                >
                    <span className={`text-gray-600 text-xs transition-transform duration-200 ${collapsed ? 'rotate-180' : ''}`}>
                        ←
                    </span>
                </button>
            </div>

            {/* 主内容区域 */}
            <div className="flex-1 flex flex-col">
                {/* 顶部标题栏 */}
                <div className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm">
                    <div className="flex justify-between items-center">
                        <div>
                            <h2 className="text-xl font-bold text-gray-800">
                                {menuItems.find(item => item.key === selectedKeys[0])?.label}
                            </h2>
                            <p className="text-sm text-gray-500 mt-1">智能小红书营销自动化平台</p>
                        </div>
                        <div className="flex items-center gap-4">
                            {isRunning && (
                                <div className="flex items-center gap-2 px-3 py-1 bg-green-100 text-green-700 rounded-full">
                                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                                    <span className="text-sm font-medium">任务运行中</span>
                                </div>
                            )}
                            <div className="text-sm text-gray-500">
                                当前时间：{new Date().toLocaleString()}
                            </div>
                        </div>
                    </div>
                </div>

                {/* 内容区域 */}
                <div className="flex-1 overflow-auto">
                    {renderContent()}
                </div>
            </div>
        </div>
    );
}