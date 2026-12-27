# -*- coding: utf-8 -*-
"""
江苏隆亿德律师事务所官方网站 — 一键确定性静态构建脚本
读取 data/firm_data.json 与 src/template.html，输出至 dist/ 目录。
"""
import json
import os
import shutil
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, 'data', 'firm_data.json')
TPL_PATH = os.path.join(ROOT, 'src', 'template.html')
ASSETS_SRC = os.path.join(ROOT, 'assets')
DIST_DIR = os.path.join(ROOT, 'dist')


def build():
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    with open(TPL_PATH, 'r', encoding='utf-8') as f:
        tpl = f.read()

    site = data.get('site', {})
    firm = data['firm']
    is_prod = site.get('mode') == 'production'
    site_url = site.get('url', 'https://www.longyidelaw.com').rstrip('/')

    # Clean & recreate dist
    if os.path.exists(DIST_DIR):
        shutil.rmtree(DIST_DIR)
    os.makedirs(DIST_DIR, exist_ok=True)
    shutil.copytree(ASSETS_SRC, os.path.join(DIST_DIR, 'assets'))

    robots_meta = (
        '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large" />'
        if is_prod
        else '<meta name="robots" content="noindex, nofollow" />'
    )
    canonical_tag = f'<link rel="canonical" href="{site_url}/" />' if is_prod else ''
    baidu_verify = (
        f'<meta name="baidu-site-verification" content="{site["baiduVerification"]}" />'
        if site.get('baiduVerification')
        else ''
    )

    ld_json = json.dumps(
        {
            '@context': 'https://schema.org',
            '@type': 'LegalService',
            'name': firm['name'],
            'alternateName': firm['englishName'],
            'url': f'{site_url}/',
            'logo': f'{site_url}/assets/favicon.svg',
            'image': f'{site_url}/{site.get("heroImage", "assets/img/hero-hall.webp")}',
            'foundingDate': '2016-03-22',
            'description': firm['tagline'],
            'address': {
                '@type': 'PostalAddress',
                'streetAddress': '崇川区工农南路88号海外联谊大厦25层',
                'addressLocality': '南通市',
                'addressRegion': '江苏省',
                'addressCountry': 'CN',
            },
            'telephone': firm['phone'],
            'email': firm['email'],
            'areaServed': ['南通市', '江苏省', '长三角地区'],
        },
        ensure_ascii=False,
        indent=2,
    )

    html = (
        tpl.replace('__ROBOTS_META__', robots_meta)
        .replace('__CANONICAL_TAG__', canonical_tag)
        .replace('__BAIDU_VERIFY__', baidu_verify)
        .replace('__SITE_URL__', site_url)
        .replace('__HERO_IMAGE__', site.get('heroImage', 'assets/img/hero-hall.webp'))
        .replace('__SPACE_IMAGE__', site.get('spaceImage', 'assets/img/space-boardroom.webp'))
        .replace('__LD_JSON__', ld_json)
        .replace('__DATA_JSON__', json.dumps(data, ensure_ascii=False))
    )

    with open(os.path.join(DIST_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)

    # Custom branded 404.html
    html_404 = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>页面未找到 — {firm['name']}</title>
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg" />
<style>
  body {{ margin:0; min-height:100vh; display:grid; place-items:center; background:#F8F6F1; color:#0E2233; font-family:'Noto Serif SC','Songti SC',serif; padding:24px; }}
  .box {{ max-width:520px; text-align:center; border:1px solid rgba(14,34,51,0.18); background:#fff; padding:48px 36px; }}
  .code {{ font-size:3.2rem; color:#96723B; margin:0 0 12px; letter-spacing:0.08em; }}
  h1 {{ font-size:1.35rem; font-weight:500; margin:0 0 14px; }}
  p {{ font-family:'Noto Sans SC','PingFang SC',sans-serif; color:#485867; font-size:0.94rem; line-height:1.8; margin:0 0 28px; }}
  a {{ display:inline-block; padding:12px 28px; background:#0E2233; color:#F8F6F1; text-decoration:none; font-family:'Noto Sans SC',sans-serif; font-size:0.9rem; letter-spacing:0.06em; }}
  a:hover {{ background:#18344B; }}
</style>
</head>
<body>
  <div class="box">
    <div class="code">404</div>
    <h1>您访问的页面不存在或已迁移</h1>
    <p>请返回{firm['name']}官方网站首页，浏览专业领域、律师团队与在线预约咨询服务。</p>
    <a href="./">返回官网首页</a>
  </div>
</body>
</html>
"""
    with open(os.path.join(DIST_DIR, '404.html'), 'w', encoding='utf-8') as f:
        f.write(html_404)

    # robots.txt
    robots_txt = (
        f"User-agent: *\nAllow: /\n\nSitemap: {site_url}/sitemap.xml\n"
        if is_prod
        else "User-agent: *\nDisallow: /\n"
    )
    with open(os.path.join(DIST_DIR, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(robots_txt)

    # sitemap.xml
    today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{site_url}/</loc>
    <lastmod>{today}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""
    with open(os.path.join(DIST_DIR, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write(sitemap_xml)

    # Prevent GitHub Pages Jekyll from ignoring files
    with open(os.path.join(DIST_DIR, '.nojekyll'), 'w', encoding='utf-8') as f:
        f.write('')

    # Write CNAME if customDomain is configured
    custom_domain = site.get('customDomain', '').strip()
    if custom_domain:
        with open(os.path.join(DIST_DIR, 'CNAME'), 'w', encoding='utf-8') as f:
            f.write(custom_domain + '\n')

    idx_size = os.path.getsize(os.path.join(DIST_DIR, 'index.html'))
    print(f"Build OK [mode={site.get('mode', 'preview')}] -> dist/index.html ({idx_size:,} bytes)")


if __name__ == '__main__':
    build()
