import puppeteer, { Browser, Page } from 'puppeteer'
import StealthPlugin from 'puppeteer-extra-plugin-stealth'
import { getRandomUserAgent } from './utils'

// 使用 puppeteer-extra 和 stealth 插件
const puppeteerExtra = require('puppeteer-extra')
puppeteerExtra.use(StealthPlugin())

export class BrowserManager {
  private static instance: BrowserManager
  private browser: Browser | null = null
  private pages: Map<string, Page> = new Map()

  private constructor() {}

  static getInstance(): BrowserManager {
    if (!BrowserManager.instance) {
      BrowserManager.instance = new BrowserManager()
    }
    return BrowserManager.instance
  }

  async getBrowser(): Promise<Browser> {
    if (!this.browser) {
      this.browser = await puppeteerExtra.launch({
        headless: 'new',
        args: [
          '--no-sandbox',
          '--disable-setuid-sandbox',
          '--disable-dev-shm-usage',
          '--disable-accelerated-2d-canvas',
          '--no-first-run',
          '--no-zygote',
          '--disable-gpu',
          '--disable-web-security',
          '--disable-features=VizDisplayCompositor'
        ]
      })
    }
    return this.browser!
  }

  async createPage(pageId: string): Promise<Page> {
    const browser = await this.getBrowser()
    const page = await browser.newPage()
    
    // 设置随机用户代理
    await page.setUserAgent(getRandomUserAgent())
    
    // 设置视口
    await page.setViewport({
      width: 1366,
      height: 768,
      deviceScaleFactor: 1
    })

    // 设置额外的请求头
    await page.setExtraHTTPHeaders({
      'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
      'Accept-Encoding': 'gzip, deflate, br',
      'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8'
    })

    // 拦截不必要的资源请求以提高性能
    await page.setRequestInterception(true)
    page.on('request', (req) => {
      const resourceType = req.resourceType()
      if (resourceType === 'stylesheet' || resourceType === 'font' || resourceType === 'image') {
        req.abort()
      } else {
        req.continue()
      }
    })

    this.pages.set(pageId, page)
    return page
  }

  async getPage(pageId: string): Promise<Page | undefined> {
    return this.pages.get(pageId)
  }

  async closePage(pageId: string): Promise<void> {
    const page = this.pages.get(pageId)
    if (page) {
      await page.close()
      this.pages.delete(pageId)
    }
  }

  async closeAllPages(): Promise<void> {
    const pages = Array.from(this.pages.values())
    for (const page of pages) {
      await page.close()
    }
    this.pages.clear()
  }

  async closeBrowser(): Promise<void> {
    await this.closeAllPages()
    if (this.browser) {
      await this.browser.close()
      this.browser = null
    }
  }

  async restart(): Promise<void> {
    await this.closeBrowser()
    await this.getBrowser()
  }
}

export const browserManager = BrowserManager.getInstance()