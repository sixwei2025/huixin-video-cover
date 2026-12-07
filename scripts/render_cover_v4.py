#!/usr/bin/env python3
"""汇芯视频封面工坊：按内容选设计，真实裁切检查。袁六伟 · 台州汇芯。"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
STYLES = {
    'sculpture': ('科技雕塑', '科技、生命科学、AI前沿'),
    'editorial': ('红黑编辑', '商业复盘、行业观察、品牌'),
    'swiss': ('瑞士构成', '教程、效率、工具方法'),
    'ink': ('东方留白', '人文、历史、哲学'),
    'signal': ('认知印刷', '心理、认知、个人成长'),
    'contrast': ('切面对比', '前后对比、测评、决策'),
}
SANS = '"HuixinSans","PingFang SC","Microsoft YaHei",sans-serif'
SERIF = '"HuixinSerif","Songti SC","Noto Serif CJK SC",serif'


def esc(s):
    return html.escape(str(s), quote=True)


def uri(path):
    p = Path(path)
    if not p.is_file():
        raise ValueError(f'素材不存在：{p}')
    mime = 'image/png' if p.suffix.lower() == '.png' else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()


def fonts():
    rules = []
    for name, fn in [('HuixinSans', 'NotoSansSC-700.ttf'), ('HuixinSerif', 'NotoSerifSC-Bold.otf')]:
        p = ROOT / 'assets/fonts' / fn
        if p.exists():
            rules.append(f'@font-face{{font-family:{name};src:url(".assets/{fn}");font-weight:100 900}}')
    return ''.join(rules)


def select_style(text, track=''):
    text = text.lower()
    # 明确的内容类型优先于标题中泛指的 AI。
    rules = [
        ('contrast', ['对比', '测评', '横评', '前后', 'vs', '选哪个']),
        ('swiss', ['教程', 'workbuddy', '实操', '软件', '工作流', '自动化']),
        ('ink', ['人文', '历史', '哲学', '庄子', '苏轼', '人生']),
        ('signal', ['心理', '认知', '偏差', '幸存者', '焦虑', '注意力']),
        ('editorial', ['商业', '复盘', '公司', '客户', '品牌', '生意']),
        ('sculpture', ['科技', '生命', '蛋白', '科学', 'ai', '模型']),
    ]
    for source in [track.lower(), text]:
        for sid, words in rules:
            if any(w in source for w in words):
                return sid
    return 'editorial'


def infer_motif(text):
    if any(w in text.lower() for w in ['生命', '蛋白', 'dna', '科学', '岁']):
        return 'helix'
    if any(w in text for w in ['时间', '效率', '小时', '工作流', '自动化']):
        return 'flow'
    return 'orbit'


def artwork(style, motif):
    """原创矢量主题隐喻；不伪装为软件界面或实际数据。"""
    defs = '''<defs>
    <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#eee9df"/><stop offset=".24" stop-color="#9c2638"/><stop offset=".49" stop-color="#e2c3bd"/><stop offset=".7" stop-color="#490d17"/><stop offset="1" stop-color="#e4ddd4"/></linearGradient>
    <linearGradient id="red" x1="0" x2="1"><stop stop-color="#750c20"/><stop offset=".48" stop-color="#e42947"/><stop offset="1" stop-color="#aa0a24"/></linearGradient>
    <radialGradient id="orb" cx="30%" cy="22%"><stop stop-color="#e5a193"/><stop offset=".5" stop-color="#ad1832"/><stop offset="1" stop-color="#300610"/></radialGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="28"/></filter>
    </defs>'''
    if style == 'sculpture':
        if motif == 'helix':
            parts = []
            for i in range(67):
                y = -120 + i * 26
                x = 540 + 285 * math.sin(i * .15)
                x2 = 540 - 285 * math.sin(i * .15)
                parts.append(f'<path d="M{x:.1f} {y} Q540 {y+32} {x2:.1f} {y}" stroke="url(#metal)" stroke-width="8" opacity=".42"/>')
                for px in (x, x2):
                    parts.append(f'<circle cx="{px:.1f}" cy="{y}" r="{18+5*math.cos(i*.15):.1f}" fill="url(#metal)"/>')
            art = ''.join(parts)
        else:
            art = '<ellipse cx="540" cy="530" rx="385" ry="170" fill="none" stroke="url(#metal)" stroke-width="110" transform="rotate(-49 540 530)"/><ellipse cx="540" cy="990" rx="385" ry="170" fill="none" stroke="url(#metal)" stroke-width="110" transform="rotate(49 540 990)"/>'
    elif style == 'editorial':
        art = '''<circle cx="760" cy="350" r="345" fill="url(#orb)"/>
        <path d="M760 5V695M415 350H1105" stroke="#e5b1a3" stroke-width="1" opacity=".25"/>
        <circle cx="760" cy="350" r="240" fill="none" stroke="#f3c3b0" opacity=".26"/>
        <rect x="0" y="1170" width="1080" height="270" fill="#c8102e"/>
        <path d="M-70 1370L430 1030L770 1330L1160 990" stroke="#ebc3b2" stroke-width="2" fill="none" opacity=".32"/>'''
    elif style == 'swiss':
        # 结构化的纸带：表示工作流的聚合，而非虚构效率数字。
        art = '''<g transform="translate(540 255) rotate(-25)">
        <rect x="-390" y="-96" width="780" height="192" rx="96" fill="#c8102e"/>
        <rect x="-230" y="-96" width="460" height="192" rx="96" fill="#f1ede4"/>
        <circle cx="-130" cy="0" r="96" fill="#111315"/><circle cx="130" cy="0" r="96" fill="#c8102e"/>
        </g><g stroke="#111315" stroke-width="2" fill="none"><path d="M135 1100H945M135 1140H945M135 1180H945M135 1220H945M135 1260H945"/></g>
        <path d="M540 1090V1330M480 1270L540 1330L600 1270" stroke="#c8102e" stroke-width="22" fill="none"/>'''
    elif style == 'ink':
        # 曲面山峦与朱砂日轮；留白承载文字。
        art = '''<circle cx="725" cy="270" r="135" fill="#b01930"/>
        <path d="M-140 560Q150 200 415 470T1200 325V550H-140Z" fill="#343831" opacity=".06"/>
        <path d="M-120 1270Q220 870 490 1150T1200 1030V1500H-120Z" fill="#1d2421" opacity=".12"/>
        <path d="M-90 1350Q190 1130 430 1230T1180 1170V1500H-90Z" fill="#1d2421" opacity=".3"/>
        <path d="M-70 1470Q200 1170 520 1350T1190 1270V1500H-70Z" fill="#1d2421" opacity=".85"/>
        <path d="M-20 1420Q320 1210 580 1370" stroke="#f2ecdf" stroke-width="2" fill="none" opacity=".5"/>'''
    elif style == 'signal':
        # 光束照亮少量点，表达注意力与选择偏差。
        points = ''.join(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#1c2420" opacity="{.15 if (x+y)%3 else .4}"/>' for x in range(40,1080,22) for y in range(60,450,22))
        art = f'''{points}<circle cx="540" cy="267" r="164" fill="#c8102e"/>
        <circle cx="540" cy="267" r="110" fill="#f0e5cf"/>
        <path d="M540 103L665 430L418 430Z" fill="#c8102e"/>
        <path d="M0 1240L1080 1100V1440H0Z" fill="#172b26"/>
        <g stroke="#f0e5cf" stroke-width="1" opacity=".28">{''.join(f'<path d="M{i} 1120L{i-200} 1500"/>' for i in range(0,1320,18))}</g>'''
    else:
        art = '''<path d="M0 0H1080V1440H0Z" fill="#141617"/>
        <path d="M830 -100L1280 -100L250 1540H-200Z" fill="url(#red)"/>
        <g fill="none" stroke="#dfd8cb" opacity=".3" stroke-width="2"><circle cx="835" cy="240" r="120"/><circle cx="835" cy="240" r="170"/><circle cx="835" cy="240" r="220"/></g>
        <path d="M-90 1170L275 1170L475 1320L705 1010L1200 1010" stroke="#f1e7d6" stroke-width="28" fill="none"/>
        <circle cx="705" cy="1010" r="29" fill="#f1e7d6"/>'''
    return f'<svg class="art" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg">{defs}{art}</svg>'


def document(style, top, accent, subtitle='', bg='', motif='orbit'):
    light = style in ('swiss', 'ink', 'signal')
    colors = {'sculpture':('#0b0b0d','#f0ece3','#e53a50'), 'editorial':('#111315','#f4eee4','#ed3451'),
              'swiss':('#f1ede4','#111315','#c8102e'), 'ink':('#f2ecdf','#1f2722','#a61b31'),
              'signal':('#f0e5cf','#172b26','#bf1632'), 'contrast':('#141617','#f3ecdf','#f3ecdf')}
    paper, fg, red = colors[style]
    image = ''
    if bg:
        image = f'<img class="bg" src="{uri(bg)}"/><div class="shade"></div>'
    elif ((style == 'sculpture' and motif == 'helix') or style in ('editorial','ink','signal')) and (ROOT/'assets/art'/f'{"helix" if style == "sculpture" else style}.png').exists():
        image = f'<img class="bg" src="{uri(ROOT / "assets/art" / (("helix" if style == "sculpture" else style)+".png"))}"/><div class="shade"></div>'
    else:
        image = artwork(style, motif)
    sub = f'<p class="subtitle" data-copy>{esc(subtitle)}</p>' if subtitle else ''
    extra = {
        'sculpture': '.shade{background:linear-gradient(0deg,rgba(10,10,12,.15),rgba(10,10,12,.2) 25%,rgba(10,10,12,.9) 43%,rgba(10,10,12,.83) 59%,transparent 82%)}.copy{filter:drop-shadow(0 3px 12px #000)}.h2{font-family:'+SERIF+'}',
        'editorial': '.h1{font-family:'+SERIF+'}.h2{font-family:'+SERIF+'}.copy:before{content:"";display:block;width:72px;height:8px;background:#c8102e;margin:0 auto 34px}.subtitle{letter-spacing:5px}',
        'swiss': '.copy{letter-spacing:-5px}.h2{font-weight:900}.subtitle{letter-spacing:4px}.copy:after{content:"";display:block;width:72px;height:8px;background:#111315;margin:32px auto 0}',
        'ink': '.h1,.h2{font-family:'+SERIF+';font-weight:700;letter-spacing:8px}.subtitle{letter-spacing:7px}.copy:after{content:"";display:block;width:10px;height:48px;background:#a61b31;margin:36px auto 0}',
        'signal': '.h1{font-family:'+SERIF+';font-size:100px;letter-spacing:8px}.h2{font-weight:900;font-size:150px}.subtitle{letter-spacing:4px}',
        'contrast': '.copy{background:#141617ed;padding:28px 12px 36px}.h2{color:#f3ecdf;font-size:156px}.h1{color:#ec3451;font-size:96px;letter-spacing:6px}.subtitle{letter-spacing:3px}',
    }[style]
    if style == 'ink' and not subtitle and all('\u4e00' <= c <= '\u9fff' for c in top+accent) and max(len(top),len(accent)) <= 5:
        extra += '.copy{display:flex;flex-direction:row-reverse;justify-content:center;gap:40px;align-items:center}.h1,.h2{writing-mode:vertical-rl;font-size:90px;letter-spacing:8px;margin:0;line-height:1.3}.copy:after{display:none}'
    if bg:
        # 自带底图已留出文字区；任意外部素材额外保护中心，避免亮底白字或暗底黑字。
        extra += f'.shade{{background:linear-gradient(0deg,transparent 5%,{paper}eb 35%,{paper}f0 65%,transparent 95%)}}'
    # 所有文字共同的中心必须是画布中心；真实 16:9 裁切区 y=416.25..1023.75。
    return f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{esc(top+accent)}</title><style>
    {fonts()}
    *{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1080px;height:1440px;overflow:hidden}}
    body{{font-family:{SANS};-webkit-font-smoothing:antialiased;background:{paper};color:{fg}}}
    .canvas{{position:relative;width:1080px;height:1440px;overflow:hidden;background:{paper}}}
    .art,.bg,.shade{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
    .grain{{position:absolute;inset:0;pointer-events:none;opacity:{'.055' if light else '.065'};mix-blend-mode:{'multiply' if light else 'screen'};background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.72' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Cpath fill='%23888' filter='url(%23n)' d='M0 0h180v180H0z'/%3E%3C/svg%3E")}}
    .copy{{position:absolute;left:135px;width:810px;top:720px;transform:translateY(-50%);text-align:center;z-index:3}}
    .h1,.h2{{display:block;font-size:148px;font-weight:900;line-height:1.16;white-space:nowrap;letter-spacing:-4px}}
    .h2{{color:{red};margin-top:10px}}.subtitle{{font-size:28px;font-weight:500;line-height:1.5;white-space:nowrap;margin-top:28px;color:{fg};opacity:.68}}
    {extra}
    </style><body><main class="canvas">{image}<div class="grain"></div><div class="copy"><h1 class="h1" data-copy>{esc(top)}</h1><p class="h2" data-copy>{esc(accent)}</p>{sub}</div></main></body></html>'''


def browser_executable():
    candidates = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
                  shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser')]
    return next((s for s in candidates if s and Path(s).is_file()), None)


FIT = '''() => {
    for(const el of document.querySelectorAll('[data-copy]')) {
      let size=parseFloat(getComputedStyle(el).fontSize);
      const measure=()=>{const r=document.createRange();r.selectNodeContents(el);return r.getBoundingClientRect()};
      while(measure().width>780 && size>20){size-=1;el.style.fontSize=size+'px'}
    }
    const copy=document.querySelector('.copy');
    if(copy.getBoundingClientRect().height>520){
      for(const el of document.querySelectorAll('[data-copy]')) el.style.fontSize=(parseFloat(getComputedStyle(el).fontSize)*.85)+'px';
    }
    return [...document.querySelectorAll('[data-copy]')].map(el=>{
      const r=document.createRange();r.selectNodeContents(el);const b=r.getBoundingClientRect();
      return {text:el.textContent,x:b.x,y:b.y,width:b.width,height:b.height,fontSize:parseFloat(getComputedStyle(el).fontSize),
        safe:b.x>=135 && b.right<=945 && b.y>=432 && b.bottom<=1008};
    });
}'''


def render(jobs, out):
    for job in jobs:
        if not job['top'].strip() or not job['accent'].strip():
            raise ValueError('两行标题均不能为空')
        if len(''.join((job['top']+job['accent']+job.get('subtitle','')).split()))>15:
            raise ValueError('封面全部文案合计超过15字；请缩短，系统不会擅自删字')
        if job['style'] not in STYLES:
            raise ValueError('未知设计风格')
        if job.get('bg'):
            with Image.open(job['bg']) as asset:asset.verify()
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    (out/'.assets').mkdir(exist_ok=True)
    for fn in ['NotoSansSC-700.ttf','NotoSerifSC-Bold.otf']:
        if (ROOT/'assets/fonts'/fn).exists():shutil.copy2(ROOT/'assets/fonts'/fn,out/'.assets'/fn)
    for fn in ['OFL-NotoSansSC.txt','OFL-NotoSerifSC.txt']:
        if (ROOT/'assets/fonts'/fn).exists():shutil.copy2(ROOT/'assets/fonts'/fn,out/'.assets'/fn)
    reports=[]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        exe=browser_executable()
        browser=pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        page=browser.new_page(viewport={'width':1080,'height':1440},device_scale_factor=16/9)
        # 自包含页面无需外网；拒绝远程字体与隐式资源请求。
        page.route('http**://**',lambda route: route.abort())
        for n, job in enumerate(jobs,1):
            style=job['style'];top=job['top'];accent=job['accent'];sub=job.get('subtitle','')
            motif=job.get('motif') or infer_motif(top+accent)
            doc=document(style,top,accent,sub,job.get('bg',''),motif)
            stem=f'{n:02d}_{style}'
            html_path=out/f'{stem}.html'
            html_path.write_text(doc,encoding='utf-8')
            page.goto(html_path.as_uri(),wait_until='load');page.evaluate('document.fonts.ready')
            page.wait_for_function('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
            checks=page.evaluate(FIT)
            if not all(c['safe'] for c in checks):
                raise ValueError('文字超出真实裁切安全区：'+json.dumps(checks,ensure_ascii=False))
            # 将实际测得字号落到 HTML，交付的 HTML 与截图保持一致。
            (out/f'{stem}.html').write_text(page.content(),encoding='utf-8')
            vertical=out/f'{stem}_3x4.jpg'
            page.screenshot(path=str(vertical),type='jpeg',quality=96,scale='css')
            # 横屏从同一个页面的真实居中窗口截取，禁止把窄竖卡拼进横屏。
            opening=out/f'{stem}_16x9.png'
            # Chrome将CSS裁切高度取整；608px对称窗口在16/9设备倍率下输出1080物理像素。
            page.screenshot(path=str(opening),clip={'x':0,'y':416,'width':1080,'height':608},scale='device')
            with Image.open(opening) as frame:
                if frame.width != 1920 or frame.height not in (1080,1081):
                    raise ValueError(f'浏览器首帧尺寸异常：{frame.size}')
                # 设备像素取整可能多出1行，只裁去该行，不进行非等比缩放。
                if frame.height == 1081:frame.crop((0,0,1920,1080)).save(opening)
            with Image.open(vertical) as im:
                im.resize((180,240),Image.Resampling.LANCZOS).save(out/f'{stem}_thumb.jpg',quality=94)
            reports.append({'style':style,'name':STYLES[style][0],'title':top+accent,
                'vertical':vertical.name,'opening':opening.name,'copy':checks,'passed':True})
            print(f'通过：{STYLES[style][0]} / {top+accent}')
        browser.close()
    (out/'quality-report.json').write_text(json.dumps({'version':'4.0.0','ideal_crop':[0,416.25,1080,1023.75],'browser_pixel_crop':[0,416,1080,1024],'covers':reports},ensure_ascii=False,indent=2))
    gallery(out,reports)
    return reports


def gallery(out,reports):
    cards=''.join(f'<article><a href="{r["vertical"]}"><img src="{r["vertical"]}" alt="{esc(r["title"])}"></a><h2>{i:02d} / {r["name"]}</h2><p>{STYLES[r["style"]][1]}</p><a href="{r["opening"]}">查看横屏首帧 ↗</a></article>' for i,r in enumerate(reports,1))
    page=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>汇芯封面设计 · v4</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#ece9e2;color:#191b1a;font-family:{SANS}}}header,main,footer{{max-width:1440px;margin:auto;padding:56px 48px}}header{{border-bottom:1px solid #c5c2bb}}header small{{letter-spacing:4px;color:#c8102e}}h1{{font-size:52px;letter-spacing:-2px;margin:22px 0 12px}}header p{{color:#676861}}main{{display:grid;grid-template-columns:repeat(3,1fr);gap:48px 28px}}article img{{width:100%;display:block;box-shadow:0 16px 36px #00000015}}h2{{font-size:16px;margin:22px 0 8px}}p,a{{font-size:13px;color:#65665f}}a{{text-decoration:none}}footer{{border-top:1px solid #c5c2bb;font-size:12px}}@media(max-width:700px){{main{{grid-template-columns:1fr 1fr;padding:24px;gap:24px 16px}}header{{padding:32px 24px}}h1{{font-size:32px}}}}
    </style><header><small>HUIXIN / COVER STUDIES / 2026</small><h1>让内容决定设计。</h1><p>六种视觉语言 · 3:4 封面与 16:9 首帧 · 点击查看原图</p></header><main>{cards}</main><footer>袁六伟 · 台州汇芯（公众号/视频号：袁六伟） · 缩略图与文字裁切已检查，审美由实际使用者判断。</footer></html>'''
    (out/'index.html').write_text(page,encoding='utf-8')
    cols=min(3,len(reports));w=420;h=560;gap=28;label=62;rows=math.ceil(len(reports)/cols)
    sheet=Image.new('RGB',(cols*w+(cols+1)*gap,rows*(h+label)+(rows+1)*gap),'#ece9e2')
    draw=ImageDraw.Draw(sheet)
    try: font=ImageFont.truetype(str(ROOT/'assets/fonts/NotoSansSC-700.ttf'),19)
    except OSError: font=ImageFont.load_default()
    for i,r in enumerate(reports):
        x=gap+(i%cols)*(w+gap);y=gap+(i//cols)*(h+label+gap)
        with Image.open(out/r['vertical']) as im: sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+h+17),f'{i+1:02d}  /  {r["name"]}',fill='#222623',font=font)
    sheet.save(out/'contact-sheet.jpg',quality=95)


def main():
    p=argparse.ArgumentParser(description='汇芯封面 v4：六套内容设计与真实裁切检查')
    p.add_argument('--list',action='store_true')
    p.add_argument('--style',choices=['auto',*STYLES],default='auto')
    p.add_argument('--track',default='')
    p.add_argument('--title-top',default='AI正在')
    p.add_argument('--title-accent',default='改写生命')
    p.add_argument('--subtitle',default='')
    p.add_argument('--bg',default='',help='本地无字主题图；不会改写或扭曲主体')
    p.add_argument('--motif',choices=['helix','flow','orbit'],default=None)
    p.add_argument('--batch',type=int,choices=[6],help='同一标题生成六种设计')
    p.add_argument('--demo',action='store_true',help='六类实际选题的设计样张')
    p.add_argument('--out',default='./covers_v4_out')
    args=p.parse_args()
    if args.list:
        for sid,(name,tracks) in STYLES.items():print(f'{sid:12} {name}：{tracks}')
        return
    if args.demo:
        jobs=[dict(style=s,top=t,accent=a,motif=m) for s,t,a,m in [
            ('sculpture','AI正在','改写生命','helix'),
            ('editorial','一人公司','如何破局','orbit'),
            ('swiss','WorkBuddy','工作流重构','flow'),
            ('ink','慢下来','才看得见','orbit'),
            ('signal','你看到的','只是幸存者','orbit'),
            ('contrast','忙一整天','还是零进展','flow')]]
    else:
        targets=list(STYLES) if args.batch else [select_style(args.title_top+args.title_accent,args.track) if args.style=='auto' else args.style]
        jobs=[dict(style=s,top=args.title_top,accent=args.title_accent,subtitle=args.subtitle,bg=args.bg,motif=args.motif) for s in targets]
    try:render(jobs,args.out)
    except ValueError as e:p.error(str(e))


if __name__=='__main__':main()
