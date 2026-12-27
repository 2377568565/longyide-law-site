# -*- coding: utf-8 -*-
"""
江苏隆亿德律师事务所官方网站 — 确定性静态构建 + SEO/GEO 预渲染脚本
读取 data/firm_data.json 与 src/template.html，输出至 dist/ 目录。
"""
import html as html_lib
import json
import os
import shutil
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, 'data', 'firm_data.json')
TPL_PATH = os.path.join(ROOT, 'src', 'template.html')
ASSETS_SRC = os.path.join(ROOT, 'assets')
DIST_DIR = os.path.join(ROOT, 'dist')


def esc(s):
    return html_lib.escape(str(s), quote=True)


def render_static_ssr_blocks(data):
    """在构建期直接静态输出核心 HTML，让不执行 JS 的爬虫（百度/必应/AI 引擎）也能 100% 抓取全部内容。"""
    firm = data['firm']
    practices = data['practices']
    lawyers = data['lawyers']
    cases = data['cases']
    insights = data['insights']
    welfare = data['publicWelfare']['items']

    plaque_html = ''.join(
        f'<div class="plaque-item"><div class="plaque-val num">{esc(s["value"])}<small>{esc(s["unit"])}</small></div>'
        f'<div class="plaque-label">{esc(s["label"])}</div></div>'
        for s in firm['stats']
    )

    prac_index_html = ''.join(
        f'<button class="practice-item-btn {"active" if i == 0 else ""}" onclick="selectPractice(\'{esc(p["id"])}\')" role="option" aria-selected="{"true" if i == 0 else "false"}">'
        f'<span><span class="practice-item-title">{esc(p["title"])}</span><span class="practice-item-en">{esc(p["en"])}</span></span>'
        f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M9 6l6 6-6 6"/></svg></button>'
        for i, p in enumerate(practices)
    )

    p0 = practices[0]
    lead0 = next((l for l in lawyers if l['name'] == p0['lead']), lawyers[0])
    prac_detail_html = (
        f'<div><div class="practice-detail-head"><h3>{esc(p0["title"])}</h3><p class="practice-detail-en">{esc(p0["en"])}</p></div>'
        f'<p class="practice-detail-summary">{esc(p0["summary"])}</p>'
        f'<div class="practice-pain"><span class="practice-pain-label">常见客户痛点与介入场景</span><p>{esc(p0["painPoints"])}</p></div>'
        f'<ul class="service-list">{"".join(f"<li>{esc(s)}</li>" for s in p0["services"])}</ul></div>'
        f'<div class="practice-foot"><button class="lead-chip" onclick="openLawyerDrawer(\'{esc(lead0["id"])}\')">'
        f'<span class="lead-seal">{esc(lead0["surname"])}</span><span><strong style="display:block;font-family:var(--serif);color:var(--ink-navy);font-size:1rem;">领域牵头：{esc(lead0["name"])}律师</strong>'
        f'<span style="font-size:0.82rem;color:var(--ink-muted);">{esc(lead0["title"])} · 点击查阅履历名片</span></span></button></div>'
    )

    team_html = ''.join(
        f'<button class="lawyer-card" onclick="openLawyerDrawer(\'{esc(l["id"])}\')" aria-label="查阅{esc(l["name"])}律师执业履历与数字名片">'
        f'<div class="lawyer-portrait tier-{esc(l["level"])}"><div class="portrait-top"><span>{esc(l["years"])}</span><span>数字名片</span></div>'
        f'<div class="portrait-monogram">{esc(l["surname"])}</div><div class="portrait-foot"><span>待置入棚拍职业照</span><span>查看详历</span></div></div>'
        f'<div class="lawyer-info"><div class="lawyer-name-row"><h3 class="lawyer-name">{esc(l["name"])}</h3><span class="lawyer-en">{esc(l["enName"])}</span></div>'
        f'<div class="lawyer-role">{esc(l["title"])}</div>'
        f'<div class="lawyer-tags">{"".join(f"<span class=\'lawyer-tag\'>{esc(pt)}</span>" for pt in l["practices"][:2])}</div></div></button>'
        for l in lawyers
    )

    case_feat_html = ''.join(
        f'<button class="case-hero-card" onclick="openCaseDrawer(\'{esc(c["id"])}\')">'
        f'<div><div class="case-meta"><span>{esc(c["category"])}</span><span class="num">{esc(c["year"])}</span></div>'
        f'<h3 style="margin-top:16px;">{esc(c["title"])}</h3></div>'
        f'<div><p>{esc(c["outcome"])}</p><div style="margin-top:18px;display:flex;justify-content:space-between;font-size:0.84rem;color:var(--bronze-light);padding-top:14px;border-top:1px solid var(--line-light);">'
        f'<span>主办律师：{esc(c["lead"])}</span><span>详阅策略与过程</span></div></div></button>'
        for c in cases[:2]
    )

    case_ledger_html = ''.join(
        f'<button class="case-row" onclick="openCaseDrawer(\'{esc(c["id"])}\')">'
        f'<span class="case-year num">{esc(c["year"])}</span><span class="case-cat">{esc(c["category"])}</span>'
        f'<span class="case-row-title">{esc(c["title"])}</span><span class="case-lead">主办：{esc(c["lead"])}</span>'
        f'<span class="case-open">阅览详情</span></button>'
        for c in cases[2:]
    )

    ins0 = insights[0]
    ins_feat_html = (
        f'<article class="insight-feature" onclick="openInsightDrawer(\'{esc(ins0["id"])}\')" tabindex="0" role="button">'
        f'<div class="insight-meta"><span>{esc(ins0["tag"])}</span><span class="num">{esc(ins0["date"])}</span><span>{esc(ins0["readTime"])}</span></div>'
        f'<h3>{esc(ins0["title"])}</h3><p>{esc(ins0["excerpt"])}</p>'
        f'<div style="display:flex;justify-content:space-between;padding-top:18px;border-top:1px solid var(--line);font-size:0.88rem;">'
        f'<span style="color:var(--ink-muted);">作者：{esc(ins0["author"])}</span><span style="color:var(--ink-navy);font-weight:500;">展开全文阅读</span></div></article>'
    )
    ins_list_html = ''.join(
        f'<button class="insight-item" onclick="openInsightDrawer(\'{esc(it["id"])}\')">'
        f'<div class="insight-item-head"><span class="insight-item-tag">{esc(it["tag"])}</span><span class="num">{esc(it["date"])} · {esc(it["author"])}</span></div>'
        f'<h4>{esc(it["title"])}</h4></button>'
        for it in insights[1:]
    )

    welfare_html = ''.join(
        f'<div class="welfare-col"><h3>{esc(w["title"])}</h3><p>{esc(w["desc"])}</p></div>'
        for w in welfare
    )

    return {
        '__SSR_PLAQUE__': plaque_html,
        '__SSR_PRAC_INDEX__': prac_index_html,
        '__SSR_PRAC_DETAIL__': prac_detail_html,
        '__SSR_TEAM__': team_html,
        '__SSR_CASE_FEAT__': case_feat_html,
        '__SSR_CASE_LEDGER__': case_ledger_html,
        '__SSR_INS_FEAT__': ins_feat_html,
        '__SSR_INS_LIST__': ins_list_html,
        '__SSR_WELFARE__': welfare_html,
    }


def build():
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    with open(TPL_PATH, 'r', encoding='utf-8') as f:
        tpl = f.read()

    site = data.get('site', {})
    firm = data['firm']
    is_prod = site.get('mode') == 'production'
    site_url = site.get('url', 'https://longyidelaw.abrdns.com').rstrip('/')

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

    verify_tags = []
    if site.get('googleVerification'):
        verify_tags.append(f'<meta name="google-site-verification" content="{esc(site["googleVerification"])}" />')
    if site.get('bingVerification'):
        verify_tags.append(f'<meta name="msvalidate.01" content="{esc(site["bingVerification"])}" />')
    if site.get('baiduVerification'):
        verify_tags.append(f'<meta name="baidu-site-verification" content="{esc(site["baiduVerification"])}" />')
    verify_block = '\n'.join(verify_tags)

    # Rich Multi-Entity JSON-LD Graph: LegalService + 14 Attorneys + FAQPage (Google/Bing/Baidu/AI GEO)
    ld_graph = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'LegalService',
                '@id': f'{site_url}/#organization',
                'name': firm['name'],
                'alternateName': [firm['shortName'], '隆亿德律所', '南通隆亿德律师事务所', firm['englishName']],
                'url': f'{site_url}/',
                'logo': f'{site_url}/assets/favicon.svg',
                'image': f'{site_url}/{site.get("heroImage", "assets/img/hero-hall.webp")}',
                'foundingDate': '2016-03-22',
                'description': f"{firm['name']}经江苏省司法厅批准设立于2016年，位于{firm['address']}，提供公司治理、知识产权诉讼、重大民商事争议、资本市场与破产重整、建设工程、刑事合规及婚姻家事法律服务。",
                'address': {
                    '@type': 'PostalAddress',
                    'streetAddress': '崇川区工农南路88号海外联谊大厦25层',
                    'addressLocality': '南通市',
                    'addressRegion': '江苏省',
                    'postalCode': '226000',
                    'addressCountry': 'CN',
                },
                'telephone': firm['phone'],
                'email': firm['email'],
                'areaServed': ['南通市', '崇川区', '江苏省', '长三角地区'],
                'hasOfferCatalog': {
                    '@type': 'OfferCatalog',
                    'name': '江苏隆亿德律师事务所核心专业领域',
                    'itemListElement': [
                        {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': p['title'], 'description': p['summary']}}
                        for p in data['practices']
                    ],
                },
            },
            {
                '@type': 'WebSite',
                '@id': f'{site_url}/#website',
                'url': f'{site_url}/',
                'name': f"{firm['name']}官方网站",
                'inLanguage': 'zh-CN',
                'publisher': {'@id': f'{site_url}/#organization'},
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {
                        '@type': 'Question',
                        'name': '江苏隆亿德律师事务所的地址在哪里？',
                        'acceptedAnswer': {
                            '@type': 'Answer',
                            'text': f"江苏隆亿德律师事务所位于{firm['address']}，立足南通崇川商务核心区，服务辐射苏沪长三角地区。",
                        },
                    },
                    {
                        '@type': 'Question',
                        'name': '江苏隆亿德律师事务所主要擅长哪些法律业务？',
                        'acceptedAnswer': {
                            '@type': 'Answer',
                            'text': '核心涵盖公司治理与商事顾问、知识产权与商业秘密（早期获国家商标数字证书备案资格）、重大民商事争议解决、资本市场与破产重整、建设工程与不动产、刑事辩护与企业合规、婚姻家事与私人财富及劳动人事与跨境商贸八大领域。',
                        },
                    },
                    {
                        '@type': 'Question',
                        'name': '江苏隆亿德律师事务所有哪些核心合伙人与执业律师？',
                        'acceptedAnswer': {
                            '@type': 'Answer',
                            'text': '律所由主任顾铁军、高级合伙人顾宇琦、合伙人蔡若岚、管宇、杨广峰、周明远、沈知行等 14 位专业执业律师组成一体化团队。',
                        },
                    },
                ],
            },
        ]
        + [
            {
                '@type': 'Attorney',
                'name': f"{l['name']}律师",
                'jobTitle': l['title'],
                'worksFor': {'@id': f'{site_url}/#organization'},
                'knowsAbout': l['practices'],
                'description': l['bio'],
            }
            for l in data['lawyers']
        ],
    }

    ld_json = json.dumps(ld_graph, ensure_ascii=False, indent=2)

    html = (
        tpl.replace('__ROBOTS_META__', robots_meta)
        .replace('__CANONICAL_TAG__', canonical_tag)
        .replace('__BAIDU_VERIFY__', verify_block)
        .replace('__SITE_URL__', site_url)
        .replace('__HERO_IMAGE__', site.get('heroImage', 'assets/img/hero-hall.webp'))
        .replace('__SPACE_IMAGE__', site.get('spaceImage', 'assets/img/space-boardroom.webp'))
        .replace('__LD_JSON__', ld_json)
        .replace('__DATA_JSON__', json.dumps(data, ensure_ascii=False))
    )

    for marker, snippet in render_static_ssr_blocks(data).items():
        html = html.replace(marker, snippet)

    with open(os.path.join(DIST_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)

    html_404 = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>页面未找到 — {esc(firm['name'])}</title>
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
    <p>请返回{esc(firm['name'])}官方网站首页，浏览专业领域、律师团队与在线预约咨询服务。</p>
    <a href="./">返回官网首页</a>
  </div>
</body>
</html>
"""
    with open(os.path.join(DIST_DIR, '404.html'), 'w', encoding='utf-8') as f:
        f.write(html_404)

    robots_txt = (
        f"User-agent: *\nAllow: /\n\nSitemap: {site_url}/sitemap.xml\n"
        if is_prod
        else "User-agent: *\nDisallow: /\n"
    )
    with open(os.path.join(DIST_DIR, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(robots_txt)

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

    with open(os.path.join(DIST_DIR, '.nojekyll'), 'w', encoding='utf-8') as f:
        f.write('')

    custom_domain = site.get('customDomain', '').strip()
    if custom_domain:
        with open(os.path.join(DIST_DIR, 'CNAME'), 'w', encoding='utf-8') as f:
            f.write(custom_domain + '\n')

    idx_size = os.path.getsize(os.path.join(DIST_DIR, 'index.html'))
    print(f"Build OK [mode={site.get('mode', 'preview')}] -> dist/index.html ({idx_size:,} bytes) | sitemap -> {site_url}/")


if __name__ == '__main__':
    build()
