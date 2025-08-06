@echo off
echo 正在启动小乔获客系统...
echo.

REM 检查是否安装了依赖
if not exist "node_modules" (
    echo 首次运行，正在安装依赖...
    npm install
    echo.
)

REM 检查数据库是否初始化
if not exist "prisma\dev.db" (
    echo 正在初始化数据库...
    npx prisma generate
    npx prisma db push
    echo.
)

REM 启动Electron应用
echo 启动Electron应用...
npm run electron-dev

pause