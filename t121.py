"""V32 reading aids, provenance placement and separate clean-reading editions."""
import html
import json
import re
from pathlib import Path

from extra import ic
from t119 import _cut_tag


CREEDS = (
    ("apostles", "ap", "使徒信经", "dove"),
    ("nicene", "ni", "尼西亚信经", "flame"),
    ("athanasian", "at", "亚他那修信经", "shield"),
)
E = html.escape

# title, icon, link, full idea, recall cue; groups describe the actual reading sequence.
CORE = (
    ("正典", "book", "bible.html#bible-acts", "从创造、堕落到救赎与成全", "应许 → 成全"),
    ("圣约", "link", "bible.html#bible-cov", "同一恩典贯通应许与成全", "代表 · 应许 · 相交"),
    ("使徒", "dove", "apostles.html#ap-struct", "洗礼中的救恩纲要", "创造主 · 救主 · 永生"),
    ("尼西亚", "flame", "nicene.html#ni-struct", "圣子同质与圣灵受敬拜", "受生 · 同质 · 赐生命"),
    ("亚他那修", "shield", "athanasian.html#at-struct", "一体三位与中保二性", "一体 · 三位 · 二性"),
    ("比较", "scale", "compare.html#cmp-table", "叙事、定义和辨界相互补充", "做了什么 · 谁来救"),
    ("背诵", "brain", "memory.html#mem-flip", "闭卷复述与主动回忆", "说出 · 核对 · 再述"),
    ("清读", "scroll", "creeds.html#cr-ap", "三份信经原文与分段背诵", "整段 · 分句 · 复述"),
)


def creed_nodes(prefix):
    return (
        ("正典", "book", f"#{prefix}-whole", "信经如何归纳整本圣经", "创造 · 救赎 · 成全"),
        ("结构", "map", f"#{prefix}-struct", "顺原文层次掌握论证", "先看整体"),
        ("年代", "clock", f"#{prefix}-tl", "追踪文本、会议与接受史", "分清证据层次"),
        ("地域", "map", f"#{prefix}-geo", "地点、语言与教会文化", "地图 · 礼仪 · 语境"),
        ("争论", "shield", f"#{prefix}-her", "辨认哪一项福音事实受到挑战", "识别越界"),
        ("逐句", "scroll", f"#{prefix}-exe", "按原句查背景、释义与经文", "句义 · 经文"),
        ("互证", "link", f"#{prefix}-conf", "用三项联合信条深入读信经", "要理 · 教义 · 恩典"),
        ("操练", "cross", f"#{prefix}-use", "把认信带入敬拜、盼望与见证", "信 · 祷告 · 服事"),
    )


MODULES = {
    "index": CORE,
    "bible": CORE[:2] + (
        ("三一", "flame", "#bible-trin", "独一真神在正典中自我启示", "一体三位"),
        ("基督", "cross", "#bible-chr", "从应许的后裔到复活的新亚当", "应许与中保"),
        ("教义", "shield", "#bible-map", "教会如何用信经说明圣经", "圣经规范认信"),
        ("辨界", "scale", "#bible-tri", "三位的区分与神性的统一", "有区分 · 无分割"),
    ),
    "compare": CORE[2:5] + (
        ("同异", "scale", "#cmp-table", "横向核对三经共有和专注的主题", "三经同信"),
        ("护栏", "shield", "#cmp-prob", "识别三份信经各自要守住的真理", "危险 → 断言"),
        ("信条", "link", "#cmp-xmap", "三项联合信条承接三经的认信", "认信 → 教导"),
        ("礼仪", "church", "#cmp-lit", "共同认信如何进入改革宗敬拜", "个人口认 · 教会同声"),
        ("现场", "map", "#cities-in-context", "四个历史现场与所守的福音", "地点 → 处境 → 真理"),
    ),
    "memory": (
        ("口诀", "brain", "#mem-mn", "用三句话建立记忆骨架", "说出三经用途"),
        ("条目", "scroll", "#mem-cr", "分段掌握三份信经", "一个图标对应一条"),
        ("导图", "map", "#mem-mind", "闭卷重画三经的关系", "叙事 · 定义 · 辨界"),
        ("翻卡", "book", "#mem-flip", "在揭晓之前先完整回答", "先回忆再核对"),
        ("自测", "shield", "#mem-quiz", "用十题检查容易混淆的教义", "说明为何"),
        ("重点", "flame", "#mem-core", "用核心句和记忆钩复习", "抓主张 · 找依据"),
    ),
    "westminster": (
        ("定位", "book", "#wm-why", "理解长老会标准的辅助作用", "同根 · 有别"),
        ("并读", "scale", "#wm-table", "比较三一基督论的表达", "一体 · 一位"),
        ("接续", "link", "#wm-creeds", "区分信经使用与会议权威", "默示 · 从属"),
        ("年代", "clock", "#wm-time", "追踪古代信经到十七世纪的脉络", "古教会 → 改革宗"),
    ),
    "sources": (
        ("原文", "scroll", "#src-exact", "核对六份指定中文原典", "CCI 正文"),
        ("研读", "book", "#src-cci", "对照礼仪、课程与教会的用法", "延伸查考"),
        ("差异", "scale", "#src-pdf", "对读网页与印刷本的文字差异", "版本记录"),
        ("版本", "clock", "#src-ver", "查看更新与固定恢复点", "日期 · 标签"),
    ),
}
MODULES.update({name: creed_nodes(prefix) for name, prefix, _, _ in CREEDS})


def memory_map(page):
    nodes = MODULES[page]
    modes = (("fit", "一屏图块", "map"), ("titles", "完整标题", "book"),
             ("structure", "结构", "link"), ("story", "故事脉络", "clock"),
             ("keys", "关键词谱", "brain"))
    tabs = []
    panels = []
    for index, (mode, text, icon) in enumerate(modes):
        selected = str(index == 0).lower()
        tab, panel = f"mm32-{mode}", f"mm32-{mode}-panel"
        tabs.append(f'<button type="button" role="tab" id="{tab}" aria-controls="{panel}" '
                    f'aria-selected="{selected}" data-mm32="{mode}" tabindex="{0 if index == 0 else -1}">'
                    f'{ic(icon, "ic sm")}<span>{text}</span></button>')
        items = []
        for order, (label, symbol, target, full, cue) in enumerate(nodes, 1):
            caption = {"fit": label, "titles": full, "structure": f"{label} · {full}",
                       "story": f"{order} · {full}", "keys": cue}[mode]
            items.append(f'<li data-tone="{(order - 1) % 4}"><a href="{E(target)}" title="{E(full)}">'
                         f'{ic(symbol, "ic sm")}<span>{E(caption)}</span></a></li>')
        panels.append(f'<div role="tabpanel" id="{panel}" aria-labelledby="{tab}"'
                      f'{"" if index == 0 else " hidden"}><ol class="mm32-grid mm32-{mode}">'
                      + "".join(items) + "</ol></div>")
    return ('<section class="mm32" id="memory-map" aria-labelledby="mm32-title">'
            '<h3 id="mm32-title">图标记忆地图</h3><div class="mm32-tabs" role="tablist" aria-label="记忆图视图">'
            + "".join(tabs) + "</div>" + "".join(panels) + "</section>")


SCENES = (
    ("约400年见证", "罗马与阿奎莱亚", "拉丁西方 · 洗礼教导", "dove",
     "鲁非努记下两地洗礼信式的措辞差异。共同骨架让受洗者把创造、基督的死与复活、教会和盼望诵为同一信仰。",
     "太28:19；罗6:3–5。海德堡问23、69–70把所信的福音与洗礼的应许相连。",
     "apostles.html#ap-geo"),
    ("325年", "尼西亚", "小亚细亚 · 主教会议", "flame",
     "关于圣子的争论逼使教会区分永恒受生与受造。若子属于受造界，道成肉身便失去了上帝亲自临到我们的意义。",
     "约1:1–3；西1:15–17。比利时信条第10条把圣子的真实神性与创造万有连起来。",
     "nicene.html#ni-geo"),
    ("381／451年", "君士坦丁堡与迦克墩", "博斯普鲁斯两岸 · 希腊语会议", "church",
     "381年的会议处境与圣灵论有关。451年的会议记录见证后来通行的长式信经，并将论证推进到同一位基督的神人二性。",
     "罗8:9–11；来2:14–18。比利时信条第11、19条分别辨明圣灵的神性与两性的联合。",
     "nicene.html#mx-ni"),
    ("约5–6世纪", "拉丁西方", "南高卢是可能区域 · 教理与礼仪", "shield",
     "《亚他那修信经》用并列和反复训练教会同时说清一体三位与一位二性。其传统名称关联亚他那修所维护的信仰，成文者无定论。",
     "约1:14；提前2:5。海德堡问15–18从救赎的需要说明为何中保必须是真神、真人。",
     "athanasian.html#at-geo"),
)

LENSES = {
    "apostles": ("为何洗礼认信从创造开始", "dove",
        "受洗者在三一之名里承认自己归属的主。称父为创造天地的主，使人知道蒙救赎的是神所造、因罪败坏的人。复活的盼望因此指向身体得赎，也支撑人在今生服事邻舍。",
        "创1:26–28；罗6:3–11；罗8:23。海德堡问26、57和69–70。"),
    "nicene": ("受生与受造，差在哪里", "flame",
        "受生指子与父永恒的位格关系，同质指子完全具有同一个神性。创造则使原来不存在的受造物存在。约翰把凡被造之物都放在藉道而造的一边，因此道是在创造者一边。教会可以敬拜耶稣，也可确信他能把我们带到父面前。",
        "约1:1–3、18；来1:1–4。比利时信条第8、10条。"),
    "athanasian": ("同一位中保怎样为人受死", "shield",
        "在十字架上受死的是子本人，他按所取的人性受苦。在这同一位里，神性保持完全，人性也保持完全。若把基督分成两个主体，就切断了救主和他亲自担当的工作；若把两性混合，便失去一位真正代表人的中保。",
        "约1:14；来2:14–18。海德堡问15–18，比利时信条第18–19条。"),
}

def theology_lens(page):
    title, icon, explanation, refs = LENSES[page]
    return (f'<aside class="call key lens32" aria-label="深读焦点">{ic(icon, "ic")}<strong>{title}</strong>'
            f'<p>{explanation}</p><p class="lens-refs">{refs}</p></aside>')


def atlas_story():
    controls = []
    panels = []
    rows = []
    for i, (date, place, culture, icon, detail, study, map_link) in enumerate(SCENES, 1):
        controls.append(f'<button type="button" data-scene="{i}" aria-pressed="{str(i == 1).lower()}" '
                        f'aria-controls="city-scene-{i}">{ic(icon, "ic sm")}<span>{date}<b>{place}</b></span></button>')
        panels.append(f'<article id="city-scene-{i}" class="city-scene" data-city="{i}">'
                      f'<h4>{ic(icon, "ic")} {place}</h4><p class="city-culture">{culture}</p>'
                      f'<p>{detail}</p><p class="city-study">{study}</p><a href="{map_link}">打开本地示意与在线地图 →</a></article>')
        rows.append(f'<tr><th scope="row">{date}</th><td>{place}</td><td>{culture}</td></tr>')
    return ('<section class="l2 cities32" id="cities-in-context"><h3>四个历史现场</h3>'
            '<p>沿洗礼、会议和教理传授回到信经形成的现场。</p>'
            '<div class="city-rail" role="group" aria-label="按现场切换">' + "".join(controls) + "</div>"
            '<div class="city-scenes">' + "".join(panels) + '</div>'
            '<details class="city-table"><summary>对照年代与文化区域</summary><table>'
            '<thead><tr><th>年代</th><th>地点</th><th>文化条件</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></details>'
            '<details class="city-video"><summary>播放短片 · 从洗礼到认信</summary>'
            '<video controls playsinline preload="none" data-poster="assets/creed-cities.webp" aria-label="四个历史现场短片" '
            'data-film="assets/creed-cities.mp4"></video><p>无声字幕版，文字内容见上方四个现场。</p></details>'
            '<p class="city-sources"><a href="https://www.newadvent.org/fathers/2711.htm">鲁非努《使徒信经释义》</a> · '
            '<a href="https://sourcebooks.web.fordham.edu/basis/chalcedon.asp">迦克墩会议原始文献译本</a> · '
            '<a href="https://ccifellowship.org/books/book-of-praise/creeds">CCI 信经</a></p></section>')


def extract_blocks(doc, pattern):
    """Move complete tagged blocks without serializing or normalizing their contents."""
    blocks = []
    offset = 0
    while match := pattern.search(doc, offset):
        start, end = _cut_tag(doc, match.start(), match[1])
        if end <= start:
            offset = match.end()
            continue
        nearest = list(re.finditer(r'<section\b[^>]*\bid="([^"]+)"', doc[:start]))
        anchor = nearest[-1][1] if nearest else "top"
        blocks.append((anchor, doc[start:end]))
        doc = doc[:start] + doc[end:]
        offset = start
    return doc, blocks


def footer_provenance(doc, page):
    about = re.search(r'<details class="about-page">', doc)
    first, last = _cut_tag(doc, about.start(), "details")
    prior = doc[first:last]
    body = prior.split('<div class="about-body">', 1)[1].removesuffix('</div></details>')
    doc = doc[:first] + doc[last:]
    if page == "index":
        doc = doc.replace('原文<b>逐字取自 CCI《赞美手册》中文版</b>。', '', 1)
    leads = {"creeds": "选一篇清读，或按句练习背诵。",
             "bc": "德布利的公开认信，从神与启示展开至教会和末日。",
             "hc": "从困苦与救赎走向感恩，主日学习从安慰出发。",
             "dort": "1618–1619 年的多特大会，以四组教义回应五项争议。"}
    if page in leads:
        doc, moved = re.subn(r'<p class="lead">.*?</p>', '<p class="lead">' + leads[page] + '</p>', doc, count=1)
        assert moved
    if page == "creeds":
        intro = re.compile(r'(<h4 class="qh">CCI 导言（原文）</h4>)(<p class="ex">.*?</p>)', re.S)
        quoted = intro.findall(doc)
        doc = intro.sub("", doc)
        body += '<div class="creed-intros">' + "".join(f"<h4>{name} · CCI 导言</h4>{pair[1]}"
            for (_, _, name, _), pair in zip(CREEDS, quoted, strict=True)) + "</div>"
        doc = doc.replace('CCI 导言与原文整段（逐字）', '信经整段原文')
    doc, links = extract_blocks(doc, re.compile(r'<(details) class="rfx rsrc"[^>]*>'))
    if links:
        body += '<details class="source-index"><summary>按章节查找原文页或学习课程</summary><ul>'
        for anchor, block in links:
            target = re.findall(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>.*?</a>', block, re.S)
            if target:
                anchors = [f'<a href="{u}" target="_blank" rel="noopener">{E("CCI 原页" if i == 0 else "学习课程")}</a>'
                           for i, u in enumerate(dict.fromkeys(target))]
                body += f'<li><a href="#{E(anchor)}">返回该节</a> · ' + " · ".join(anchors) + '</li>'
        body += '</ul></details>'
    doc, notes = extract_blocks(doc, re.compile(r'<(p) class="pdfnote"[^>]*>'))
    body += "".join(block for _, block in notes)
    pdf_pages = sorted({int(number) for number in re.findall(r'<q class="pdfq" data-p="(\d+)"', doc + body)})
    if pdf_pages:
        body += '<p>《中国改革宗教会敬拜手册》2015 版印刷页码：' + "、".join(
            f'<span data-pdf-page="{p}">第 {p} 页</span>' for p in pdf_pages) + '。</p>'
    return doc.replace('</main>', '<details class="about-page" id="page-sources"><summary>来源、版本与说明</summary>'
                       '<div class="about-body">' + body + '</div></details></main>', 1)


DOCK_PATHS = {
    "back": '<path d="m12 5-7 7 7 7M5 12h14"/>',
    "fwd": '<path d="m12 5 7 7-7 7M19 12H5"/>',
    "top": '<path d="M5 4h14m-7 5v11m-5-6 5-5 5 5"/>',
    "bot": '<path d="M5 20h14M12 4v11m-5-5 5 5 5-5"/>',
    "home": '<path d="m3 11 9-7 9 7M6 10v10h12V10m-8 10v-6h4v6"/>',
}


def dock_icon(name):
    return ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
            'stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + DOCK_PATHS[name] + '</svg>')


def apply(doc, page, version):
    doc = doc.replace("</head>", f'<link rel="stylesheet" href="assets/reading-v32.css?v={version}"></head>', 1)
    # Map switches and directory levels must work when their controls first appear.
    # Map tiles and the Leaflet library still load only when an online source is picked.
    early_scripts = ("app", "t89", "t91", "t117", "t120")
    standalone = "".join(f'<script src="assets/{name}.js?v={version}" defer></script>' for name in early_scripts)
    doc = re.sub(r'data-chain="([^"]+)"', lambda match: 'data-chain="' + ",".join(
        name for name in match[1].split(",") if name not in (*early_scripts, "t102")
    ) + '"', doc, count=1)
    doc = doc.replace('<script src="assets/t97.js', standalone + '<script src="assets/t97.js', 1)
    doc = doc.replace("</body>", f'<script src="assets/reading-v32.js?v={version}" defer></script></body>', 1)
    doc = footer_provenance(doc, page)
    if page in MODULES:
        if page == "index":
            start = doc.index('<header class="hero"')
        else:
            start = doc.index('<header class="l1h')
        _, end = _cut_tag(doc, start, "header")
        tools = ('<div class="mark-view32" role="group" aria-label="笔记标记视图"><b>笔记标记</b>'
                 '<button type="button" data-mark-view="core">核心 · 实线</button>'
                 '<button type="button" data-mark-view="discern">难点 · 虚线</button>'
                 '<button type="button" data-mark-view="all" aria-pressed="true">全部标记</button>'
                 '<button type="button" data-mark-view="quiet">清爽阅读</button></div>')
        lens = theology_lens(page) if page in LENSES else ''
        doc = doc[:end] + memory_map(page) + (tools if 'class="mk-' in doc else '') + lens + doc[end:]
    if page == "creeds":
        clean = '<nav class="clean-links" aria-label="三份独立清读版">' + "".join(
            f'<a href="reader-{name}.html">{ic(icon, "ic sm")}{title}</a>' for name, _, title, icon in CREEDS
        ) + '</nav>'
        start = doc.index('<header class="l1h')
        _, end = _cut_tag(doc, start, "header")
        doc = doc[:end] + clean + doc[end:]
    if page == "compare":
        start = doc.index('<section class="l2', doc.index('id="memory-map"'))
        doc = doc[:start] + atlas_story() + doc[start:]
    for name, old in (("back", "←"), ("fwd", "→"), ("top", "⤒"), ("bot", "⤓"), ("home", "🏠")):
        attr = 'href="index.html"[^>]+aria-label="回到首页"' if name == "home" else f'data-nv="{name}"'
        doc = re.sub(rf'(<(?:button|a)\b[^>]*{attr}[^>]*>){old}', lambda m: m[1] + dock_icon(name), doc, count=1)
    return doc


def clean_pages(version):
    records = json.loads(Path("data/creeds.json").read_text(encoding="utf-8"))
    for key, prefix, title, icon in CREEDS:
        record = records[key]
        paragraphs = ''.join('<p>' + E(re.sub(r'⟦\d+⟧', '', text)) + '</p>' for text in record["paras"])
        siblings = []
        for other, _, name, _ in CREEDS:
            current = ' aria-current="page"' if other == key else ''
            siblings.append(f'<a href="reader-{other}.html"{current}>{name}</a>')
        navigation = '<details class="clean-dock"><summary aria-label="快捷导航" title="快捷导航">⋮</summary><nav aria-label="快捷导航">'
        for name, label, target in (("back", "后退", ""), ("fwd", "前进", ""), ("top", "到顶部", "#top"),
                                    ("bot", "到底部", "#bot"), ("home", "回到首页", "index.html")):
            glyph = dock_icon(name)
            if target:
                navigation += f'<a href="{target}" aria-label="{label}" title="{label}">{glyph}</a>'
            else:
                navigation += f'<button type="button" data-clean-nav="{name}" aria-label="{label}" title="{label}">{glyph}</button>'
        navigation += '</nav></details>'
        page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 清读版 · {version}</title><link rel="stylesheet" href="assets/reading-v32.css"></head>
<body class="clean32" id="top"><main id="main"><nav class="clean-links" aria-label="清读版">{"".join(siblings)}<a href="creeds.html#cr-{prefix}">背诵练习</a></nav>
<article aria-labelledby="reader-title"><h1 id="reader-title">{ic(icon, "ic")} {title}</h1><div class="clean-text">{paragraphs}</div></article>
<button class="reader-print" type="button" data-print>打印</button>
<details class="about-page" id="page-sources"><summary>来源、版本与说明</summary><p><a href="{E(record["url"])}">CCI《赞美手册》中文原文</a>。段落按指定网页排版。</p></details>
<span id="bot"></span></main>{navigation}<script defer src="assets/reading-v32.js"></script></body></html>'''
        Path(f"reader-{key}.html").write_text(page, encoding="utf-8")
