/** @type {import('next').NextConfig} */
const nextConfig = {
  // 配置静态导出（用于Electron）
  output: 'export',

  // 禁用图片优化
  images: {
    unoptimized: true
  },

  // 配置 trailing slash
  trailingSlash: true,

  // Electron环境下的配置
  assetPrefix: process.env.NODE_ENV === 'production' ? './' : '',

  experimental: {
    serverComponentsExternalPackages: ['puppeteer-extra', 'puppeteer-extra-plugin-stealth'],
    // 允许在Electron中使用
    esmExternals: false
  },

  webpack: (config, { isServer }) => {
    if (!isServer) {
      config.target = 'electron-renderer'
    }

    config.resolve.fallback = {
      ...config.resolve.fallback,
      fs: false,
      net: false,
      tls: false,
      path: false,
      os: false,
    };
    return config;
  },
}

module.exports = nextConfig