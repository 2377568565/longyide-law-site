const path = require('path');
const http = require('http');
const fs = require('fs');
const { chromium } = require('C:\\Users\\Ethan\\.gemini\\antigravity\\scratch\\node_modules\\playwright');

const DIST = path.resolve(__dirname, '..', 'dist');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.webp': 'image/webp',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8'
};

function startStaticServer() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const clean = (req.url || '/').split('?')[0];
      let filePath = path.join(DIST, clean === '/' ? 'index.html' : clean);
      if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        filePath = path.join(DIST, '404.html');
        res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
        fs.createReadStream(filePath).pipe(res);
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
    srv.listen(0, '127.0.0.1', () => {
      const { port } = srv.address();
      resolve({ srv, url: `http://127.0.0.1:${port}/` });
    });
  });
}

(async () => {
  const { srv, url } = await startStaticServer();
  const browser = await chromium.launch();
  const errors = [];

  try {
    // Desktop 1440x900
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
    page.on('pageerror', e => errors.push('pageerror: ' + e.message));
    page.on('response', r => { if (r.url().startsWith(url) && r.status() >= 400) errors.push(`HTTP ${r.status()}: ${r.url()}`); });

    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(600);

    const deskCheck = await page.evaluate(() => {
      const imgs = [...document.querySelectorAll('img')];
      const badImgs = imgs.filter(i => i.naturalWidth === 0).map(i => i.src);
      return {
        imgCount: imgs.length,
        badImgs,
        scrollW: document.documentElement.scrollWidth,
        innerW: window.innerWidth,
        lawyerCount: document.querySelectorAll('.lawyer-card').length
      };
    });

    // Core interactions
    await page.locator('.practice-item-btn').nth(1).click();
    await page.locator('.lawyer-card', { hasText: '顾宇琦' }).click();
    await page.waitForTimeout(300);
    const drawerText = await page.locator('#drawerBody').textContent();
    if (!drawerText.includes('顾宇琦')) throw new Error('Drawer open failed');
    await page.locator('.drawer-close').click();
    await page.fill('#cName', '测试委托人');
    await page.fill('#cPhone', '13800000000');
    await page.fill('#cDesc', '测试预约咨询');
    await page.click('#consultForm button[type="submit"]');
    const fb = await page.locator('#formFeedback').textContent();
    if (!fb.includes('LYD-')) throw new Error('Form feedback missing');
    await ctx.close();

    // Mobile 390x844
    const mCtx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    const mPage = await mCtx.newPage();
    mPage.on('console', m => { if (m.type() === 'error') errors.push('mobile console: ' + m.text()); });
    mPage.on('pageerror', e => errors.push('mobile pageerror: ' + e.message));
    await mPage.goto(url, { waitUntil: 'domcontentloaded' });
    await mPage.waitForTimeout(500);
    const mobCheck = await mPage.evaluate(() => ({
      scrollW: document.documentElement.scrollWidth,
      innerW: window.innerWidth
    }));
    await mCtx.close();

    const result = { errors, deskCheck, mobCheck };
    console.log(JSON.stringify(result, null, 2));

    const ok =
      errors.length === 0 &&
      deskCheck.badImgs.length === 0 &&
      deskCheck.lawyerCount === 14 &&
      deskCheck.scrollW <= deskCheck.innerW &&
      mobCheck.scrollW <= mobCheck.innerW;
    process.exitCode = ok ? 0 : 1;
  } finally {
    await browser.close();
    srv.close();
  }
})();
