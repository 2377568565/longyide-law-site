# 江苏隆亿德律师事务所官方网站工程

采用 **「方案一 · 君子如玉 · 东方新法典」** 视觉系统构建的静态官网工程，支持：
- **现阶段（内部审稿）**：推送至 GitHub `main` 分支后，自动构建并发布到 GitHub Pages 供主任与合伙人手机微信审阅（默认标记为测试预览，防止未定稿占位数据被搜索引擎误收）。
- **正式上线（国内备案域名）**：完成律所主体 ICP 备案并配置国内轻量服务器 Secrets 后，推送至 `main` 分支即可 **15 秒自动同步国内服务器**，同时开启完整百度/必应 SEO 与结构化数据。

## 目录说明

- `data/firm_data.json`：全站唯一数据源（律所基础信息、14 位律师、8 大业务、代表业绩、洞察文章、党建公益）。
- `assets/img/`：律所空间与建筑视觉图（WebP）；后续替换为实拍图时直接同名覆盖即可。
- `assets/lawyers/`：律师个人职业棚拍照片存放目录；在 `data/firm_data.json` 对应律师项下填入 `"photo": "assets/lawyers/姓名.webp"` 即可自动显示真实肖像。
- `src/template.html`：主页面模板。
- `scripts/build.py`：一键静态构建脚本（输出至 `dist/`，含 `index.html`、`404.html`、`robots.txt`、`sitemap.xml`）。
- `scripts/verify.js`：Playwright 桌面端（1440px）与移动端（390px）真机质检脚本。

## 日常更新与发布流程

1. 修改 `data/firm_data.json` 或放入新照片到 `assets/`；
2. 运行构建与质检：
   ```powershell
   python scripts/build.py
   node scripts/verify.js
   ```
3. 提交并推送到 GitHub `main` 分支，GitHub Actions 自动上线。

## 切换为正式域名上线清单（备案下号后）

1. 在 `data/firm_data.json` 的 `site` 字段中将 `"mode"` 改为 `"production"`，将 `"url"` 改为正式域名（例如 `"https://www.longyidelaw.com"`）；
2. 在 GitHub 仓库 `Settings -> Secrets and variables -> Actions` 中配置 4 个变量：
   - `CN_SERVER_HOST`：国内轻量服务器公网 IP
   - `CN_SERVER_USER`：登录用户名（如 `root` 或 `deploy`）
   - `CN_SERVER_SSH_KEY`：SSH 私钥
   - `CN_SERVER_DIR`：Nginx 网站根目录（如 `/var/www/longyidelaw`）
3. 推送到 `main`，`.github/workflows/deploy-cn-server.yml` 自动同步至国内服务器。
