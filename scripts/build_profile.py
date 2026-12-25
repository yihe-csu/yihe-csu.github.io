from pathlib import Path
from html import escape
from datetime import date
import json, base64, sys, hashlib, re

ROOT = Path(__file__).resolve().parent.parent
INLINE_ASSETS = '--inline' in sys.argv
UPDATE_MANIFEST = '--update-manifest' in sys.argv

inventory = json.loads((ROOT / 'data/papers.json').read_text(encoding='utf-8'))
papers = {p['id']: p for p in inventory['papers']}
manifest = json.loads((ROOT / 'data/figures.json').read_text(encoding='utf-8'))
activities_data = json.loads((ROOT / 'data/activities.json').read_text(encoding='utf-8'))
site_data = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))

PIN_ICO_SVG = (
    '<svg class="yp-loc-pin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'
)

COPY_ICO_SVG = (
    '<span class="yp-copy-ico" aria-hidden="true">'
    '<svg class="ico-copy" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>'
    '</svg>'
    '<svg class="ico-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M20 6 9 17l-5-5"/>'
    '</svg>'
    '</span>'
)

labels_en = {
    'sage': ('SAGE · method overview', 'Full SAGE framework: gene selection, dual-view embedding and downstream analysis.'),
    'stedge': ('stEDGE · method overview', 'Thumbnail shows the intact overview panel. Enlarged view shows the complete framework and supporting modules.'),
    'coprojnet': ('CoProjNet · model architecture', 'Thumbnail shows the model architecture. Enlarged view includes downstream projection applications.'),
    'clb': ('CLB · routing framework', 'Route classification and forwarding in the PFC-aware coflow load balancing framework.'),
    'rlb_icpp': ('RLB · conference framework', 'PFC prediction and rerouting modules in the ICPP conference version.'),
    'rlb_ton': ('RLB · in-network recirculation', 'In-network packet recirculation and forwarding decisions in the journal extension.'),
    'talb_iwqos': ('TaLB · tensor-aware forwarding', 'Tensor priority parsing, congestion estimation and forwarding in the IWQoS version.'),
    'talb_ton': ('TaLB · bandwidth allocation', 'The extended framework includes BRT-driven bandwidth allocation.'),
    'colb': ('CoLB · initial-path assignment', 'Original workflow figure, Fig. 3 on page 3 of the supplied CoLB manuscript.'),
    'quietpath': ('QuietPath · exposure control', 'Budgeted path exposure, emergence of a straggler path and sticky isolation.'),
    'iterapred': ('IteraPred · overall framework', 'Overall framework integrating phase-aware prioritization, loss budgeting and prediction-guided weighted spraying.'),
    'stepstagger': ('StepStagger · sender-side shaping', 'Sender-side control at collective launch and a comparison of synchronized bursts with smoothed injection.'),
}

labels_zh = {
    'sage': ('SAGE · 方法总览', 'SAGE 完整框架：任务导向基因选择、双视图嵌入融合与下游空间域分析。'),
    'stedge': ('stEDGE · 方法总览', '缩略图展示核心总览面板；放大视图包含完整框架与支撑模块。'),
    'coprojnet': ('CoProjNet · 模型架构', '缩略图展示模型核心架构；放大视图包含下游神经元投射预测应用。'),
    'clb': ('CLB · 路由框架', 'PFC 感知 Coflow 负载均衡框架中的路径分类与转发机制。'),
    'rlb_icpp': ('RLB · 会议版框架', 'ICPP 会议版中的 PFC 预测与重路由模块。'),
    'rlb_ton': ('RLB · 网内循环转发', '期刊扩展版中的网内数据包循环（in-network recirculation）与转发决策。'),
    'talb_iwqos': ('TaLB · 张量感知转发', 'IWQoS 会议版中的张量优先级解析、拥塞估计与转发机制。'),
    'talb_ton': ('TaLB · 带宽分配扩展', '期刊扩展版中引入基于 BRT 驱动的动态带宽分配机制。'),
    'colb': ('CoLB · 初始路径分配', 'CoLB 论文原工作流示意（论文第 3 页 Fig. 3）。'),
    'quietpath': ('QuietPath · 路径暴露控制', '预算化路径暴露、拖尾路径（straggler）出现及粘性隔离机制。'),
    'iterapred': ('IteraPred · 整体框架', '融合阶段感知优先级、丢包容忍预算与预测引导加权喷洒的整体架构。'),
    'stepstagger': ('StepStagger · 发送端突发整形', '集合通信启动时的发送端整形控制，以及同步突发与平滑注入的对比。'),
}

topics_en = {
    'sage': 'Gene selection · dual-view graphs · spatial domains',
    'stedge': 'Boundary modeling · tissue hierarchy · gene programs',
    'coprojnet': 'Co-projection graphs · cross-attention · multi-label prediction',
    'clb': 'PFC prediction · coflow completion · routing',
    'rlb_icpp': 'PFC awareness · rerouting · packet recirculation',
    'rlb_ton': 'Lossless networks · reordering · programmable switches',
    'talb_iwqos': 'Tensor priority · tensor integrity · load balancing',
    'talb_ton': 'Tensor awareness · bandwidth allocation · heterogeneous training',
    'colb': 'Collective readiness · QP assignment · coordination cost',
    'quietpath': 'Path exposure · synchronization tails · isolation',
    'iterapred': 'Iteration prediction · gradient importance · lossy RDMA',
    'stepstagger': 'Collective launch · adaptive windows · burst shaping',
}

topics_zh = {
    'sage': '基因选择 · 双视图图学习 · 空间域识别',
    'stedge': '边界建模 · 组织层级结构 · 基因程序',
    'coprojnet': '共投射图 · 交叉注意力 · 多标签预测',
    'clb': 'PFC 预测 · Coflow 完成时间 · 路由调度',
    'rlb_icpp': 'PFC 感知 · 重路由 · 网内循环转发',
    'rlb_ton': '无损网络 · 乱序抑制 · 可编程交换机',
    'talb_iwqos': '张量优先级 · 张量完整性 · 负载均衡',
    'talb_ton': '张量感知 · 带宽分配 · 异构分布式训练',
    'colb': '集合通信就绪 · QP 路径分配 · 协同开销',
    'quietpath': '路径暴露控制 · 同步长尾 · 异常路径隔离',
    'iterapred': '迭代周期预测 · 梯度重要性 · 有损 RDMA',
    'stepstagger': '集合通信启动 · 自适应窗口 · 突发整形',
}

summaries_zh = {
    'sage': '面向空间转录组学的任务导向基因选择与双视图图表示学习方法，实现可解释的组织空间域识别。',
    'stedge': '通过边界引导的多尺度建模，重构空间转录组中的层级组织域、过渡界面与多尺度基因程序。',
    'coprojnet': '融合基因表达与解剖空间位置的共投射感知学习框架，用于多目标神经元投射预测。',
    'clb': '面向无损数据中心网络的 PFC 预测与 Coflow 感知负载均衡方案，有效降低流完成延迟。',
    'rlb_icpp': '结合 PFC 感知重路由与数据包循环机制，在无损网络中实现抗乱序的高效负载均衡。',
    'rlb_ton': 'RLB 的期刊扩展设计，利用网内循环转发在无损数据中心中从根源缓解数据包乱序问题。',
    'talb_iwqos': '融合张量完整性与优先级的张量感知负载均衡机制，加速分布式深度神经网络训练。',
    'talb_ton': 'TaLB 的期刊扩展方案，进一步结合 BRT 驱动带宽分配以适配异构分布式训练场景。',
    'colb': '面向 RDMA 网络的集合通信感知初始 QP 路径分配，结合代价感知准入与精确模板复用。',
    'quietpath': '面向分布式训练的同步感知路径暴露控制，抑制异常路径导致的同步长尾放大。',
    'iterapred': '结合训练迭代周期性、梯度重要性与有界丢包容忍的迭代感知预测式负载均衡方案。',
    'stepstagger': '在同步分布式训练的集合通信启动阶段进行发送端主动突发整形，平滑流量冲击。',
}

status_zh_map = {
    'Published': '已发表',
    'Accepted': '已录用',
    'Preprint': '预印本',
    'Under review': '审稿中',
    'Under review (second round)': '审稿中 · 二审',
    'Preparing for submission': '投稿准备中',
}

i18n_en = {
    'copiedEmail': 'Copied {addr} ✓',
    'copiedBib': 'BibTeX copied to clipboard ✓',
    'copiedPatent': 'Copied {num} ✓',
    'jumpBackPrefix': 'Back to {label}',
    'recentUpdatesLabel': 'Recent updates',
    'showingCount': 'Showing {n} papers',
    'sectionCount': '{n} papers',
    'fieldSpatial': 'Spatial Omics · Minimalist Graph',
    'portraitCursorIdle': 'TAP / HOLD',
    'portraitCursorCrit': 'BREAK!',
    'portraitToastDark': 'Switched to Dark Studio mode',
    'portraitToastLight': 'Switched to Light Editorial mode',
    'fieldNetwork': 'RDMA Fabric · Geometric Grid',
    'cmdGroupPapers': 'Publications',
    'cmdGroupSoftware': 'Software & Tools',
    'cmdGroupActivities': 'Academic Activities',
    'cmdGroupPatents': 'Inventor Records',
    'cmdGroupActions': 'Quick Actions',
    'cmdTagCode': 'Software',
    'cmdTagTool': 'AI Tool',
    'cmdCopyEmail': 'Copy email address',
    'cmdThemeDark': 'Switch to Dark studio theme',
    'cmdThemeLight': 'Switch to Light editorial theme',
    'cmdMorphField': 'Morph Hero topology canvas',
    'cmdReplayIntro': 'Replay opening choreography',
    'cmdSwitchLang': 'Switch to Chinese (中文版)',
    'switchLangHref': './zh.html',
    'cmdEmpty': 'No matching papers, tools or commands.',
}

i18n_zh = {
    'copiedEmail': '已复制 {addr} ✓',
    'copiedBib': 'BibTeX 已复制到剪贴板 ✓',
    'copiedPatent': '已复制专利号 {num} ✓',
    'jumpBackPrefix': '返回 {label}',
    'recentUpdatesLabel': '近期动态',
    'showingCount': '当前显示 {n} 篇论文',
    'sectionCount': '{n} 篇',
    'fieldSpatial': '空间转录组 · 极简空间图谱',
    'portraitCursorIdle': '连击 / 长按',
    'portraitCursorCrit': '临界突破!',
    'portraitToastDark': '已切换至深色工作室模式',
    'portraitToastLight': '已切换至浅色纸感模式',
    'fieldNetwork': 'RDMA 网络 · 几何拓扑网格',
    'cmdGroupPapers': '学术论文',
    'cmdGroupSoftware': '科研软件与工具',
    'cmdGroupActivities': '学术活动',
    'cmdGroupPatents': '发明专利',
    'cmdGroupActions': '快捷操作',
    'cmdTagCode': '科研软件',
    'cmdTagTool': 'AI 工具',
    'cmdCopyEmail': '复制联系邮箱',
    'cmdThemeDark': '切换至深色工作室主题',
    'cmdThemeLight': '切换至浅色纸感主题',
    'cmdMorphField': '切换首屏动态拓扑场',
    'cmdReplayIntro': '重播首屏 UI 联动开场',
    'cmdSwitchLang': '切换至英文版 (English)',
    'switchLangHref': './index.html',
    'cmdEmpty': '未找到匹配的论文、软件或快捷命令。',
}


def asset_src(filename):
    if INLINE_ASSETS:
        return 'data:image/webp;base64,' + base64.b64encode((ROOT / 'assets' / filename).read_bytes()).decode()
    return f'./assets/{filename}'


def build_figures(labels_map):
    figs = {}
    for m in manifest:
        k = m['id']
        label, caption = labels_map[k]
        figs[k] = {
            'label': label,
            'alt': caption,
            'caption': caption,
            'thumb': asset_src(m['thumbnail']),
            'full': asset_src(m['full']),
        }
    return figs


def make_bibtex(k, p):
    status = p['status']
    if status not in ('Published', 'Accepted', 'Preprint'):
        return ''
    venue = p.get('venue') or ''
    year = p.get('year') or 2026
    authors_bib = ' and '.join(a.rstrip('*') for a in p['display_authors'])
    first_surname = p['display_authors'][0].rstrip('*').split()[-1].lower()
    cite_key = f'{first_surname}{year}{k.replace("_", "")}'
    is_conf = any(x in venue for x in ('ICPP', 'IWQoS', 'ISPA'))
    entry_type = 'inproceedings' if is_conf else 'article'
    venue_field = 'booktitle' if is_conf else 'journal'
    doi_url = p['public_links'].get('paper', '')
    doi = doi_url.replace('https://doi.org/', '') if doi_url.startswith('https://doi.org/') else ''
    lines = [
        f'@{entry_type}{{{cite_key},',
        f'  title     = {{{p["title"]}}},',
        f'  author    = {{{authors_bib}}},',
        f'  {venue_field:<9} = {{{venue}}},',
        f'  year      = {{{year}}},',
    ]
    if doi:
        lines.append(f'  doi       = {{{doi}}},')
    elif doi_url:
        lines.append(f'  url       = {{{doi_url}}},')
    if status == 'Accepted':
        lines.append('  note      = {Accepted},')
    lines[-1] = lines[-1].rstrip(',')
    lines.append('}')
    return '\n'.join(lines)


def authors_html(p):
    out = []
    for a in p['display_authors']:
        is_corr = a.endswith('*')
        clean = escape(a.rstrip('*'))
        if clean == 'Yi He':
            clean = '<strong>Yi He</strong>'
        if is_corr:
            clean += '<sup title="Corresponding author">*</sup>'
        out.append(clean)
    return ', '.join(out)


def render_article(k, lang='en'):
    p = papers[k]
    is_zh = (lang == 'zh')
    status = p['status']
    cls = 'published' if status == 'Published' else 'accepted' if status == 'Accepted' else 'review' if status.startswith('Under review') else 'preprint'
    status_group = 'published' if status in ('Published', 'Accepted') else 'inprogress'
    if is_zh:
        display_status = status_zh_map.get(status, status)
    else:
        display_status = 'Under review · second round' if status == 'Under review (second round)' else status

    name = p['family']
    if k in ('rlb_icpp', 'talb_iwqos'):
        name += ' / 会议版' if is_zh else ' / Conference'
    if k in ('rlb_ton', 'talb_ton'):
        name += ' / 期刊扩展版' if is_zh else ' / Journal extension'

    title = escape(p['title'])
    plink = p['public_links'].get('paper')
    if plink:
        title = f'<a href="{escape(plink)}" target="_blank" rel="noopener noreferrer">{title}</a>'

    if p['venue']:
        v = p['venue'].replace('ISPA 2026 — ANS Special Session', 'ISPA · ANS Special Session')
        suffix = f' · {p["year"]}' if p['year'] else (' · 审稿中' if is_zh else ' · submitted manuscript')
        venue = f'<em>{escape(v)}</em>' + suffix
    else:
        if is_zh:
            venue = '投稿准备中' if status == 'Preparing for submission' else '审稿中论文'
        else:
            venue = 'Manuscript in preparation' if status == 'Preparing for submission' else 'Manuscript under review'

    if is_zh:
        linklabels = {'paper': '论文', 'code': '代码', 'docs': '文档', 'data': '数据', 'acceptance': '录用名单'}
        view_fig_label = '查看大图'
        enlarge_label = '放大查看 ↗'
        cursor_zoom = '放大看图'
        copy_bib_label = '复制 BibTeX'
        summary_text = summaries_zh[k]
        topic_text = topics_zh[k]
        cap_label, cap_full = labels_zh[k]
    else:
        linklabels = {'paper': 'Paper', 'code': 'Code', 'docs': 'Docs', 'data': 'Data', 'acceptance': 'Acceptance'}
        view_fig_label = 'View figure'
        enlarge_label = 'Inspect ↗'
        cursor_zoom = 'ZOOM ↗'
        copy_bib_label = 'Copy BibTeX'
        summary_text = p['summary_en']
        topic_text = topics_en[k]
        cap_label, cap_full = labels_en[k]

    links = ''.join(
        f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{linklabels[key]} <span class="yp-arrow ne" aria-hidden="true">↗</span></a>'
        for key, url in p['public_links'].items() if key in linklabels
    )
    links += f'<button type="button" data-open-figure="{k}">{view_fig_label} <span class="yp-arrow ne" aria-hidden="true">↗</span></button>'

    bib = make_bibtex(k, p)
    bib_block = ''
    if bib:
        links += f'<button type="button" data-toggle-bib="{k}" aria-expanded="false">BibTeX</button>'
        bib_block = (
            f'<div class="yp-bib-collapse" id="yp-bib-{k}" aria-hidden="true">'
            f'<div class="yp-bib-inner"><div class="yp-bibtex-box">'
            f'<div class="yp-bibtex-head"><span>BibTeX</span>'
            f'<button type="button" data-copy-bib="{k}"><span>{copy_bib_label}</span>{COPY_ICO_SVG}</button></div>'
            f'<pre>{escape(bib)}</pre></div></div></div>'
        )

    relation = ''
    if p['relation']:
        if p['relation']['type'] == 'conference_version':
            other = p['relation']['journal_extension_id']
            rel_label = '期刊扩展版' if is_zh else 'Journal extension'
            arrow_cls, arrow_ch = 'down', '↓'
        else:
            other = p['relation']['conference_version_id']
            rel_label = '会议版' if is_zh else 'Conference version'
            arrow_cls, arrow_ch = 'up', '↑'
        rel_tail = f' · 属于 {p["family"]} 系列研究' if is_zh else f' · part of the {p["family"]} research series'
        relation = f'<p class="yp-relation"><a href="#yp-paper-{other}">{rel_label} <span class="yp-arrow {arrow_cls}" aria-hidden="true">{arrow_ch}</span></a>{rel_tail}</p>'

    aria_fig = f'放大查看 {escape(p["family"])} 研究配图' if is_zh else f'Enlarge {escape(p["family"])} research figure'
    return f'''<article class="yp-paper" id="yp-paper-{k}" data-paper="{k}" data-track="{p['track']}" data-status-group="{status_group}" data-reveal>
 <div class="yp-paper-meta"><span class="yp-method">{escape(name)}</span><span class="yp-status {cls}">{escape(display_status)}</span></div>
 <h3>{title}</h3>
 <p class="yp-authors">{authors_html(p)}</p><p class="yp-venue">{venue}</p>
 <div class="yp-paper-body"><figure><button type="button" class="yp-figure-button yp-spotlight" data-open-figure="{k}" data-cursor="{cursor_zoom}" aria-label="{aria_fig}"><img data-paper-image="{k}" alt="{escape(cap_full)}"><span class="yp-expand" aria-hidden="true">{enlarge_label}</span></button><figcaption>{escape(cap_label)}</figcaption></figure>
 <div><p class="yp-summary">{escape(summary_text)}</p><p class="yp-topicline">{escape(topic_text)}</p><div class="yp-paper-links">{links}</div>{relation}</div></div>
 {bib_block}
 </article>'''


def render_papers(lang='en'):
    spatial = '\n'.join(render_article(k, lang) for k in ['sage', 'stedge', 'coprojnet'])
    subgroups = [
        ('PFC 感知负载均衡 · PFC-aware load balancing' if lang == 'zh' else 'PFC-aware load balancing', ['clb', 'rlb_icpp', 'rlb_ton']),
        ('训练语义感知网络 · Training-aware networking' if lang == 'zh' else 'Training-aware networking', ['talb_iwqos', 'talb_ton', 'colb']),
        ('同步敏感通信优化 · Synchronization-sensitive communication' if lang == 'zh' else 'Synchronization-sensitive communication', ['quietpath', 'iterapred', 'stepstagger']),
    ]
    network = ''
    for label, keys in subgroups:
        network += f'<div class="yp-subgroup-wrap"><div class="yp-subgroup" data-reveal>{escape(label)}</div>\n' + '\n'.join(render_article(k, lang) for k in keys) + '\n</div>\n'
    return spatial, network


def render_activities_and_patents(lang='en'):
    is_zh = (lang == 'zh')
    gallery_map = {}
    items_html = []

    for idx, c in enumerate(activities_data['conferences']):
        cid = c['id']
        loc = c['location_zh'] if is_zh else c['location_en']
        role_label = c['role_zh'] if is_zh else c['role_en']
        date_str = c['date_zh'] if is_zh else c['date_en']
        full_name = c['full_name_zh'] if is_zh else c['full_name_en']
        venue_note = c.get('venue_note_zh' if is_zh else 'venue_note_en')
        banner_alt = c['banner_alt_zh'] if is_zh else c['banner_alt_en']
        banner_key = f'{cid}-banner'
        banner_src = asset_src(c['banner'])

        gallery_map[banner_key] = {
            'label': f'{c["acronym"]} · {loc}',
            'alt': banner_alt,
            'caption': f'{full_name} · {date_str} · {loc}',
            'full': banner_src,
        }

        work_html = ''
        if c.get('work'):
            w = c['work']
            kicker = '工作' if is_zh else 'Work'
            if w['external']:
                work_html = (
                    f'<a class="yp-work-chip" href="{escape(w["href"])}" target="_blank" rel="noopener noreferrer">'
                    f'<span class="yp-work-chip-kicker">{kicker} ·</span> {escape(w["short"])} '
                    f'<span class="yp-arrow ne" aria-hidden="true">↗</span></a>'
                )
            else:
                work_html = (
                    f'<a class="yp-work-chip" href="{escape(w["href"])}">'
                    f'<span class="yp-work-chip-kicker">{kicker} ·</span> {escape(w["short"])} '
                    f'<span class="yp-arrow up" aria-hidden="true">↑</span></a>'
                )

        photos_html = ''
        photos = c.get('photos') or []
        if photos:
            tiles = []
            cursor_photo = '看原图' if is_zh else 'VIEW ↗'
            tag_label = '现场' if is_zh else 'Photo'
            for p in photos:
                pid = p['id']
                p_thumb = asset_src(p['thumb'])
                p_full = asset_src(p['full'])
                p_label = p['label_zh'] if is_zh else p['label_en']
                p_cap = p['caption_zh'] if is_zh else p['caption_en']
                gallery_map[pid] = {
                    'label': p_label,
                    'alt': p_cap,
                    'caption': p_cap,
                    'full': p_full,
                }
                tiles.append(
                    f'<button type="button" class="yp-photo-tile" data-open-gallery="{pid}" data-cursor="{cursor_photo}" aria-label="{escape(p_label)}">'
                    f'<img src="{p_thumb}" alt="{escape(p_cap)}" loading="lazy" decoding="async" style="object-position:{p["pos"]}">'
                    f'<span class="yp-photo-tag" aria-hidden="true">{tag_label} ↗</span>'
                    f'</button>'
                )
            if len(photos) == 1:
                note_kicker = 'ON-SITE · 现场记录' if is_zh else 'ON-SITE MOMENT'
                note_cap = photos[0]['caption_zh'] if is_zh else photos[0]['caption_en']
                tiles.append(
                    f'<div class="yp-photo-note"><span class="yp-photo-note-title">{note_kicker}</span><p>{escape(note_cap)}</p></div>'
                )
            photos_html = f'<div class="yp-conf-photos" data-count="{len(photos)}">{"".join(tiles)}</div>'

        venue_part = f'<span class="yp-conf-dot" aria-hidden="true">·</span><span>{escape(venue_note)}</span>' if venue_note else ''
        cursor_banner = '看海报' if is_zh else 'POSTER'
        role_cls = f'is-{c["role"]}'
        delay = min(idx * 45, 180)
        banner_w, banner_h = (1440, 360) if cid in ('iwqos2024', 'icpp2023') else (1440, 480)
        items_html.append(
            f'<div class="yp-tl-item" id="yp-conf-{cid}" data-role="{c["role"]}" data-reveal style="--rd:{delay}ms">'
            f'<div class="yp-tl-rail"><span class="yp-tl-date">{escape(c["date_key"])}</span><span class="yp-tl-dot" aria-hidden="true"></span></div>'
            f'<article class="yp-conf-card yp-spotlight">'
            f'<button type="button" class="yp-conf-banner-btn" data-open-gallery="{banner_key}" data-cursor="{cursor_banner}" aria-label="{escape(banner_alt)}">'
            f'<img src="{banner_src}" alt="{escape(banner_alt)}" width="{banner_w}" height="{banner_h}" loading="lazy" decoding="async"></button>'
            f'<div class="yp-conf-body">'
            f'<div class="yp-conf-top"><h3 class="yp-conf-loc">{PIN_ICO_SVG}<span>{escape(loc)}</span></h3>'
            f'<span class="yp-role-pill {role_cls}">{escape(role_label)}</span></div>'
            f'<div class="yp-conf-meta-row"><div class="yp-conf-meta">'
            f'<span class="yp-conf-acronym">{escape(c["acronym"])}</span>'
            f'<span class="yp-conf-dot" aria-hidden="true">·</span><span>{escape(date_str)}</span>{venue_part}'
            f'</div>{work_html}</div>'
            f'{photos_html}'
            f'</div></article></div>'
        )

    timeline_html = f'<div class="yp-timeline">\n' + '\n'.join(items_html) + '\n</div>'

    # Part 2: Patents 2x3 Bento Grid (Zero inventor rank!)
    granted_cnt = sum(1 for p in activities_data['patents'] if p['status'] == 'granted')
    pending_cnt = sum(1 for p in activities_data['patents'] if p['status'] != 'granted')
    if is_zh:
        summary_html = (
            f'<div class="yp-patent-summary" data-reveal>'
            f'<div class="yp-patent-stats">'
            f'<span class="yp-patent-stat is-granted"><strong>{granted_cnt}</strong>项已授权中国发明专利</span>'
            f'<span class="yp-patent-stat is-pending"><strong>{pending_cnt}</strong>项已公开实审申请</span>'
            f'<span class="yp-patent-stat">共同发明人</span>'
            f'</div>'
            f'<span class="yp-patent-verified">公开记录核实于 2026.12</span>'
            f'</div>'
        )
    else:
        summary_html = (
            f'<div class="yp-patent-summary" data-reveal>'
            f'<div class="yp-patent-stats">'
            f'<span class="yp-patent-stat is-granted"><strong>{granted_cnt}</strong>Granted Chinese Invention Patents</span>'
            f'<span class="yp-patent-stat is-pending"><strong>{pending_cnt}</strong>Published Application</span>'
            f'<span class="yp-patent-stat">Co-inventor</span>'
            f'</div>'
            f'<span class="yp-patent-verified">Public records verified Dec 2026</span>'
            f'</div>'
        )

    patent_cards = []
    for idx, pat in enumerate(activities_data['patents']):
        num = pat['number']
        st_cls = 'published' if pat['status'] == 'granted' else 'review'
        st_label = pat['status_zh'] if is_zh else pat['status_en']
        title = pat['title_zh'] if is_zh else pat['title_en']
        date_str = pat['date_zh'] if is_zh else pat['date_en']
        copy_title = f'复制专利号 {num}' if is_zh else f'Copy patent number {num}'
        rel_html = ''
        if pat.get('related_work'):
            rw = pat['related_work']
            rel_prefix = '相关' if is_zh else 'Related'
            rel_html = f'<a class="yp-patent-rel" href="{escape(rw["href"])}">{rel_prefix} · {escape(rw["short"])} <span class="yp-arrow up" aria-hidden="true">↑</span></a>'
        delay = min((idx % 2) * 65, 130)
        patent_cards.append(
            f'<article class="yp-patent-card yp-spotlight" id="yp-patent-{pat["id"].lower()}" data-reveal style="--rd:{delay}ms">'
            f'<div class="yp-patent-head">'
            f'<div class="yp-patent-id-group">'
            f'<a class="yp-patent-num" href="{escape(pat["url"])}" target="_blank" rel="noopener noreferrer">{escape(num)} <span class="yp-arrow ne" aria-hidden="true">↗</span></a>'
            f'<button type="button" class="yp-patent-copy" data-copy-patent="{escape(num)}" title="{escape(copy_title)}" aria-label="{escape(copy_title)}">{COPY_ICO_SVG}</button>'
            f'</div>'
            f'<span class="yp-status {st_cls}">{escape(st_label)}</span>'
            f'</div>'
            f'<h3 class="yp-patent-title">{escape(title)}</h3>'
            f'<div class="yp-patent-foot"><span>{escape(date_str)}</span>{rel_html}</div>'
            f'</article>'
        )

    patents_html = summary_html + '\n<div class="yp-patent-grid">\n' + '\n'.join(patent_cards) + '\n</div>'
    return timeline_html, patents_html, gallery_map


def build_backdrops():
    specs = {
        'sage':        ('ADVANCED SCIENCE · 2026', 'SAGE · 21 PAGES',           None,                              None),
        'stedge':      ('BIORXIV · 2026',          'STEDGE · 65 PAGES',         None,                              None),
        'coprojnet':   ('BIORXIV · 2026',          'COPROJNET · PREPRINT',      None,                              None),
        'clb':         ('HCIS · 2024',             'CLB · 18 PAGES',            None,                              None),
        'rlb_icpp':    ('ICPP 2023',               'SALT LAKE CITY · USA',      'activities/icpp2023-banner.webp', '48% center'),
        'rlb_ton':     ('IEEE/ACM TON · 2024',     'RLB · JOURNAL EXTENSION',   None,                              None),
        'talb_iwqos':  ('IWQOS 2024',              'GUANGZHOU · CHINA',         'activities/iwqos2024-banner.webp','78% center'),
        'talb_ton':    ('IEEE/ACM TON · REVIEW',   'TALB · SECOND ROUND',       None,                              None),
        'colb':        ('ISPA 2026',               'KUALA LUMPUR · MALAYSIA',   'activities/ispa2026-banner.webp', '74% center'),
        'quietpath':   ('COMPUTER NETWORKS · 2026', 'QUIETPATH · PUBLISHED',     None,                              None),
        'iterapred':   ('ITERAPRED · REVIEW',      'ITERATION-AWARE RDMA',      None,                              None),
        'stepstagger': ('STEPSTAGGER · REVIEW',    'PROACTIVE BURST SHAPING',   None,                              None),
    }
    data = {}
    for pid, (wm, sub, conf_banner, conf_pos) in specs.items():
        pages = [asset_src(f'pages/{pid}-p{i}.webp') for i in range(1, 6)]
        entry = {'watermark': wm, 'submark': sub, 'pages': pages}
        if conf_banner:
            entry['conf_banner'] = asset_src(conf_banner)
            entry['conf_pos'] = conf_pos
        data[pid] = entry
    return data


def render_site_sections(lang='en'):
    is_zh = (lang == 'zh')
    link_names = (
        {'code': '代码', 'docs': '文档', 'data': '数据', 'releases': '发行版'}
        if is_zh else
        {'code': 'Code', 'docs': 'Docs', 'data': 'Data', 'releases': 'Releases'}
    )

    news_html = '\n'.join(
        f'<li><span class="yp-news-date">{escape(item["date"])}</span>'
        f'<span>{item["html_zh"] if is_zh else item["html_en"]}</span></li>'
        for item in site_data['news']
    )

    sw_rows = []
    for idx, sw in enumerate(site_data['software']):
        delay_attr = f' style="--rd:{idx * 50}ms"' if idx else ''
        desc = sw['desc_zh'] if is_zh else sw['desc_en']
        links = ''.join(
            f'<a href="{escape(l["url"])}" target="_blank" rel="noopener noreferrer">'
            f'{link_names[l["kind"]]} <span class="yp-arrow ne" aria-hidden="true">↗</span></a>'
            for l in sw['links']
        )
        sw_rows.append(
            f'<div class="yp-software-row yp-spotlight" data-reveal{delay_attr}>'
            f'<a class="yp-software-name" href="{escape(sw["url"])}" target="_blank" rel="noopener noreferrer">{escape(sw["name"])}</a>'
            f'<div class="yp-software-main"><p class="yp-software-desc">{escape(desc)}</p>'
            f'<span class="yp-stack-tag">{escape(sw["stack"])}</span></div>'
            f'<div class="yp-software-links">{links}</div></div>'
        )
    software_html = '\n'.join(sw_rows)

    tool_cards = []
    for idx, t in enumerate(site_data['tools']):
        delay_attr = f' style="--rd:{idx * 70}ms"' if idx else ''
        label = t['label_zh'] if is_zh else t['label_en']
        desc = t['desc_zh'] if is_zh else t['desc_en']
        links = ''.join(
            f'<a href="{escape(l["url"])}" target="_blank" rel="noopener noreferrer">'
            f'{link_names[l["kind"]]} <span class="yp-arrow ne" aria-hidden="true">↗</span></a>'
            for l in t['links']
        )
        tool_cards.append(
            f'<article class="yp-tool yp-spotlight" id="yp-tool-{escape(t["id"])}" data-reveal{delay_attr}>'
            f'<div><div class="yp-tool-head"><p class="yp-tool-label">{escape(label)}</p>'
            f'<span class="yp-tool-live" aria-hidden="true"></span></div>'
            f'<h3>{escape(t["name"])}</h3><p>{escape(desc)}</p></div>'
            f'<div class="yp-tool-links">{links}</div></article>'
        )
    tools_html = '\n'.join(tool_cards)
    return news_html, software_html, tools_html


def build_zh_fragment(studio_css, studio_js, spatial_zh, network_zh, figures_zh, timeline_zh, patents_zh, gallery_zh, backdrops, news_zh, software_zh, tools_zh):
    portrait_src = asset_src('portrait.webp')
    portrait_dark_src = asset_src('portrait-dark.webp')
    style_tag = f'  <style>{studio_css}</style>\n' if INLINE_ASSETS else ''
    script_tag = f'  <script>{studio_js}</script>\n' if INLINE_ASSETS else ''
    return f'''<div id="yihe-academic-preview" data-theme="auto" data-lang="zh" data-field-mode="spatial" aria-label="何熠 学术主页">
{style_tag}
  <div class="yp-scroll-progress" aria-hidden="true"><div class="yp-scroll-progress-bar"></div></div>
  <div class="yp-grain" aria-hidden="true"></div>

  <!-- Studio Opening Choreography (FLIP Entity Dock × Swiss 1px Drafting Axis) -->
  <div class="yp-intro" id="yp-intro" aria-hidden="true">
    <div class="yp-intro-curtain"></div>
    <div class="yp-intro-axis"></div>
    <span class="yp-intro-mark"></span>
    <div class="yp-intro-portrait">
      <img class="yp-intro-img yp-intro-img-light" src="{portrait_src}" alt="" width="156" height="156" decoding="async">
      <img class="yp-intro-img yp-intro-img-dark" src="{portrait_dark_src}" alt="" width="156" height="156" decoding="async">
      <span class="yp-intro-shutter"></span>
    </div>
    <div class="yp-intro-meta">
      <span class="yp-intro-code">YIHE-CSU · 学术主页</span>
      <span class="yp-intro-sub">空间转录组 × RDMA 网络系统</span>
    </div>
    <span class="yp-intro-skip">点击或滚动跳过</span>
  </div>

  <div class="yp-ambient" aria-hidden="true">
    <div class="yp-ambient-glow"></div>
    <canvas class="yp-hero-canvas"></canvas>
  </div>

  <!-- Paper Hover Atmospheric Backdrop (Left Venue × Right Manuscript Fan) -->
  <div class="yp-paper-stage" id="yp-paper-stage" aria-hidden="true">
    <div class="yp-stage-left">
      <div class="yp-stage-conf-wrap"><img class="yp-stage-conf-img" alt=""></div>
      <div class="yp-stage-wm-wrap">
        <span class="yp-stage-wm-bar"></span>
        <span class="yp-stage-watermark"></span>
        <span class="yp-stage-submark"></span>
      </div>
    </div>
    <div class="yp-stage-right">
      <div class="yp-sheet-stack">
        <div class="yp-sheet" data-slot="0"><img alt=""></div>
        <div class="yp-sheet" data-slot="1"><img alt=""></div>
        <div class="yp-sheet" data-slot="2"><img alt=""></div>
        <div class="yp-sheet" data-slot="3"><img alt=""></div>
        <div class="yp-sheet" data-slot="4"><img alt=""></div>
      </div>
    </div>
  </div>

  <div class="yp-stage">
    <header>
      <div class="yp-topline yp-hero-reveal" style="--d:20ms">
        <button type="button" class="yp-wordmark" data-replay-intro data-cursor="重播开场" title="点击重播开场联动动画"><span class="yp-mark" aria-hidden="true"></span> yihe-csu / 学术主页</button>
        <div class="yp-top-controls">
          <button type="button" class="yp-cmd-trigger" data-open-cmd data-magnetic data-cursor="快速检索" aria-label="打开命令面板">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
            <span>快速检索</span>
            <span class="yp-kbd">⌘K</span>
          </button>
          <div class="yp-seg yp-lang-switch" aria-label="语言切换">
            <span class="yp-seg-thumb" aria-hidden="true"></span>
            <a href="./index.html" hreflang="en" lang="en">EN</a>
            <span class="yp-seg-item is-current" aria-current="page">中文</span>
          </div>
          <div class="yp-seg yp-appearance" role="group" aria-label="界面主题">
            <span class="yp-seg-thumb" aria-hidden="true"></span>
            <button type="button" data-theme-choice="auto" aria-pressed="true">自动</button>
            <button type="button" data-theme-choice="light" aria-pressed="false">浅色</button>
            <button type="button" data-theme-choice="dark" aria-pressed="false">深色</button>
          </div>
        </div>
      </div>

      <div class="yp-hero">
        <div>
          <div class="yp-hero-meta-row yp-hero-reveal" style="--d:90ms">
            <p class="yp-eyebrow">计算方法与科研软件 · COMPUTATIONAL METHODS &amp; SOFTWARE</p>
            <div class="yp-field-switch" role="group" aria-label="交互式背景模拟">
              <div class="yp-seg yp-field-seg">
                <span class="yp-seg-thumb" aria-hidden="true"></span>
                <button type="button" data-field-choice="spatial" aria-pressed="true" title="极简空间颗粒图谱背景"><span class="yp-field-dot" aria-hidden="true"></span>空间转录组</button>
                <button type="button" data-field-choice="network" aria-pressed="false" title="极简 RDMA 几何网格背景"><span class="yp-field-dot" aria-hidden="true"></span>RDMA 网络</button>
              </div>
            </div>
          </div>
          <h1 class="yp-name yp-hero-reveal" style="--d:170ms">何熠<span class="yp-en-sub" lang="en">Yi He</span></h1>
          <p class="yp-role yp-hero-reveal" style="--d:240ms">
            <span>博士研究生 · 中南大学（Central South University）</span>
            <span class="yp-role-badge">欢迎学术交流与合作</span>
          </p>
          <p class="yp-bio yp-hero-reveal" style="--d:310ms">致力于面向<strong>空间转录组学</strong>的可解释计算方法研究，涵盖组织空间域结构解析、过渡界面建模与神经元投射预测；同时研究面向分布式训练的<strong>数据中心网络</strong>与 RDMA 通信优化。</p>
          <div class="yp-socials yp-hero-reveal" style="--d:390ms">
            <a class="yp-link-primary" href="https://github.com/yihe-csu" target="_blank" rel="noopener noreferrer" data-magnetic data-cursor="GITHUB">GitHub <span class="yp-arrow ne" aria-hidden="true">↗</span></a>
            <a href="https://orcid.org/0009-0005-7430-428X" target="_blank" rel="noopener noreferrer" data-magnetic>ORCID <span class="yp-arrow ne" aria-hidden="true">↗</span></a>
            <button type="button" class="yp-copy-btn" data-copy-email="yihe_csu@csu.edu.cn" data-magnetic data-cursor="复制邮箱" title="点击复制 yihe_csu@csu.edu.cn">
              <span>yihe_csu@csu.edu.cn</span>
              {COPY_ICO_SVG}
            </button>
            <a href="#yp-contact" data-magnetic>学术交流 <span class="yp-arrow down" aria-hidden="true">↓</span></a>
          </div>
        </div>

        <aside class="yp-hero-side yp-hero-reveal" style="--d:260ms" aria-label="个人照片与研究方向">
          <div class="yp-portrait-wrap">
            <div class="yp-portrait-frame" role="button" tabindex="0" data-portrait-toggle data-cursor="连击 / 长按" aria-label="连续快速点击或长按头像切换浅色与深色主题" title="连续快点或长按切换明暗主题">
              <img class="yp-portrait yp-portrait-light" src="{portrait_src}" alt="何熠个人照片" width="268" height="268" draggable="false">
              <img class="yp-portrait yp-portrait-dark" src="{portrait_dark_src}" alt="" aria-hidden="true" width="268" height="268" draggable="false">
              <span class="yp-portrait-veil" aria-hidden="true"></span>
              <span class="yp-portrait-ripple" aria-hidden="true"></span>
              <span class="yp-portrait-flash" aria-hidden="true"></span>
              <svg class="yp-posture-svg" viewBox="0 0 268 268" fill="none" aria-hidden="true">
                <rect class="yp-posture-track" x="1.5" y="1.5" width="265" height="265" rx="13" ry="13"/>
                <path class="yp-posture-arc yp-posture-arc-l" d="M 134 1.5 H 14.5 A 13 13 0 0 0 1.5 14.5 V 253.5 A 13 13 0 0 0 14.5 266.5 H 134" pathLength="100"/>
                <path class="yp-posture-arc yp-posture-arc-r" d="M 134 1.5 H 253.5 A 13 13 0 0 1 266.5 14.5 V 253.5 A 13 13 0 0 1 253.5 266.5 H 134" pathLength="100"/>
              </svg>
            </div>
          </div>
          <div class="yp-research-index">
            <a class="yp-track-card yp-spotlight" href="#yp-spatial" data-track-hover="spatial" data-cursor="查看方向">
              <div class="yp-track-head">
                <span class="yp-track-kicker">01 / 空间组学 · SPATIAL OMICS</span>
                <span class="yp-arrow down" aria-hidden="true">↓</span>
              </div>
              <p class="yp-index-title">组织结构与细胞身份</p>
              <p class="yp-index-desc">空间域 · 过渡界面 · 神经元投射</p>
            </a>
            <a class="yp-track-card yp-spotlight" href="#yp-networks" data-track-hover="network" data-cursor="查看方向">
              <div class="yp-track-head">
                <span class="yp-track-kicker">02 / 网络系统 · NETWORK SYSTEMS</span>
                <span class="yp-arrow down" aria-hidden="true">↓</span>
              </div>
              <p class="yp-index-title">分布式训练通信优化</p>
              <p class="yp-index-desc">RDMA · 负载均衡 · 集合通信</p>
            </a>
          </div>
        </aside>
      </div>
    </header>

    <div class="yp-nav-wrap yp-hero-reveal" style="--d:440ms">
      <nav class="yp-nav" aria-label="栏目导航">
        <button type="button" class="yp-nav-brand" data-btt aria-label="回到顶部" title="回到顶部">
          <span class="yp-nav-brand-dot" aria-hidden="true"></span>
          <span>何熠</span>
        </button>
        <div class="yp-nav-links">
          <span class="yp-nav-indicator" aria-hidden="true"></span>
          <a href="#yp-spatial"><span>01</span>空间组学</a>
          <a href="#yp-networks"><span>02</span>数据中心网络</a>
          <a href="#yp-software"><span>03</span>科研软件</a>
          <a href="#yp-tools"><span>04</span>AI 开发工具</a>
          <a href="#yp-activities"><span>05</span>学术与专利</a>
        </div>
        <div class="yp-nav-quick">
          <button type="button" class="yp-cmd-trigger yp-nav-cmd" data-open-cmd aria-label="打开命令面板">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
            <span class="yp-kbd">⌘K</span>
          </button>
        </div>
      </nav>
    </div>

    <main>
      <section class="yp-news" data-reveal aria-label="近期动态">
        <div class="yp-news-head">近期动态</div>
        <ul class="yp-news-list">{news_zh}</ul>
      </section>

      <div class="yp-filter-row" data-reveal>
        <div class="yp-filter-bar" role="group" aria-label="按论文状态筛选">
          <span class="yp-filter-underline" aria-hidden="true"></span>
          <button type="button" class="yp-filter-btn" data-filter="all" aria-pressed="true">全部论文 (12)</button>
          <button type="button" class="yp-filter-btn" data-filter="published" aria-pressed="false">已发表与录用 (6)</button>
          <button type="button" class="yp-filter-btn" data-filter="inprogress" aria-pressed="false">预印本与在审 (6)</button>
        </div>
        <span class="yp-filter-count" aria-live="polite">当前显示 12 篇论文</span>
      </div>

      <section class="yp-section" id="yp-spatial" aria-labelledby="yp-spatial-title">
        <div class="yp-section-head" data-reveal><span class="yp-section-number">01</span><div><div class="yp-section-title-row"><h2 id="yp-spatial-title">空间转录组学与计算生物学</h2><span class="yp-section-count" data-section-count="yp-spatial">03 篇</span></div><p class="yp-section-note">面向组织空间域、过渡界面与神经元投射的可解释计算建模（论文题目、作者与期刊保留英文原貌）。</p></div></div>
        <div>{spatial_zh}</div>
      </section>

      <section class="yp-section" id="yp-networks" aria-labelledby="yp-networks-title">
        <div class="yp-section-head" data-reveal><span class="yp-section-number">02</span><div><div class="yp-section-title-row"><h2 id="yp-networks-title">数据中心网络与分布式训练</h2><span class="yp-section-count" data-section-count="yp-networks">09 篇</span></div><p class="yp-section-note">面向无损网络的 PFC 感知负载均衡、训练语义建模与同步敏感通信优化。</p></div></div>
        <div>{network_zh}</div>
      </section>

      <section class="yp-section" id="yp-software" aria-labelledby="yp-software-title">
        <div class="yp-section-head" data-reveal><span class="yp-section-number">03</span><div><h2 id="yp-software-title">科研软件</h2><p class="yp-section-note">面向实际研究与分析场景的开源代码包与文档教程。</p></div></div>
        <div class="yp-software-list">{software_zh}</div>
      </section>

      <section class="yp-section" id="yp-tools" aria-labelledby="yp-tools-title">
        <div class="yp-section-head" data-reveal><span class="yp-section-number">04</span><div><h2 id="yp-tools-title">AI 开发工具</h2><p class="yp-section-note">围绕日常 AI 编程工作流打造的轻量级 Windows 原生桌面工具。</p></div></div>
        <div class="yp-tools">{tools_zh}</div>
      </section>

      <section class="yp-section" id="yp-activities" aria-labelledby="yp-activities-title">
        <div class="yp-section-head" data-reveal><span class="yp-section-number">05</span><div><h2 id="yp-activities-title">学术活动与发明专利</h2><p class="yp-section-note">学术会议报告、参会交流足迹及中国发明专利记录。</p></div></div>
        <div class="yp-subgroup" data-reveal>学术活动 · ACADEMIC ACTIVITIES</div>
        {timeline_zh}
        <div class="yp-subgroup" data-reveal style="padding-top:42px">发明专利情况 · INVENTOR RECORDS</div>
        {patents_zh}
      </section>

      <section class="yp-contact yp-spotlight" id="yp-contact" data-reveal aria-labelledby="yp-contact-title">
        <div><h2 id="yp-contact-title">学术交流与合作</h2><p>欢迎围绕可解释空间转录组学、组织空间结构与神经元投射预测，以及面向分布式训练的 RDMA 网络与通信优化开展交流与合作。</p></div>
        <div class="yp-contact-links">
          <button type="button" class="yp-copy-btn" data-copy-email="yihe_csu@csu.edu.cn" data-cursor="复制邮箱" title="点击复制邮箱">
            <span>yihe_csu@csu.edu.cn</span>
            {COPY_ICO_SVG}
          </button>
          <a href="https://github.com/yihe-csu" target="_blank" rel="noopener noreferrer">GitHub 主页 <span class="yp-arrow ne" aria-hidden="true">↗</span></a>
          <a href="https://orcid.org/0009-0005-7430-428X" target="_blank" rel="noopener noreferrer">ORCID 档案 <span class="yp-arrow ne" aria-hidden="true">↗</span></a>
        </div>
      </section>
    </main>

    <footer class="yp-footer" aria-label="页尾状态与快捷入口">
      <div class="yp-colophon-loc">
        <span class="yp-clock-dot" aria-hidden="true"></span>
        <span>中国 · 长沙</span>
        <span class="yp-colophon-sep" aria-hidden="true">·</span>
        <time class="yp-live-clock" data-live-clock>--:--:--</time>
        <span class="yp-colophon-tz">UTC+8</span>
      </div>
      <div class="yp-colophon-coords">28.17° N, 112.93° E · 12 篇论文 · 6 项专利<span data-gc-wrap hidden> · <span data-gc-count></span> 次访问</span></div>
      <div class="yp-colophon-actions">
        <button type="button" class="yp-footer-btn" data-open-cmd>⌘K 检索</button>
        <span class="yp-colophon-sep" aria-hidden="true">·</span>
        <button type="button" class="yp-footer-btn" data-replay-intro>重播开场</button>
        <span class="yp-colophon-sep" aria-hidden="true">·</span>
        <a href="./index.html" hreflang="en" lang="en">English</a>
        <span class="yp-colophon-sep" aria-hidden="true">·</span>
        <button type="button" class="yp-footer-btn" data-btt>回顶 <span class="yp-arrow up" aria-hidden="true">↑</span></button>
      </div>
    </footer>
  </div>

  <!-- Studio Zoom / Pan Lightbox -->
  <div class="yp-lightbox" id="yp-lightbox" role="dialog" aria-modal="true" aria-label="研究配图查看器" hidden>
    <div class="yp-lb-top">
      <div class="yp-lb-meta">
        <span class="yp-lb-counter">01 / 12</span>
        <span class="yp-lb-title"></span>
      </div>
      <div class="yp-lb-toolbar">
        <button type="button" class="yp-lb-btn" data-lb-zoom-out aria-label="缩小">−</button>
        <button type="button" class="yp-lb-btn" data-lb-zoom-reset aria-label="重置缩放">100%</button>
        <button type="button" class="yp-lb-btn" data-lb-zoom-in aria-label="放大">+</button>
        <button type="button" class="yp-lb-btn" data-lb-close data-magnetic aria-label="关闭大图">Esc ×</button>
      </div>
    </div>
    <div class="yp-lb-stage">
      <button type="button" class="yp-lb-btn yp-lb-nav yp-lb-prev" data-lb-prev data-magnetic aria-label="上一张配图">←</button>
      <div class="yp-lb-canvas"><img class="yp-lb-img" alt=""></div>
      <button type="button" class="yp-lb-btn yp-lb-nav yp-lb-next" data-lb-next data-magnetic aria-label="下一张配图">→</button>
    </div>
    <div class="yp-lb-bottom">
      <p class="yp-lb-caption"></p>
      <span class="yp-lb-hint">滚轮或双击缩放 · 拖拽平移 · ← / → 切换配图</span>
    </div>
  </div>

  <!-- Global Command Palette (⌘K) -->
  <div class="yp-cmd-backdrop" id="yp-cmd" role="dialog" aria-modal="true" aria-label="全局快捷命令面板" hidden>
    <div class="yp-cmd-dialog">
      <div class="yp-cmd-head">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        <input type="text" class="yp-cmd-input" placeholder="检索论文、方法、科研软件或快捷操作…" autocomplete="off" spellcheck="false">
        <span class="yp-kbd">ESC</span>
      </div>
      <div class="yp-cmd-list"></div>
      <div class="yp-cmd-foot">
        <span>↑↓ 选择 · ↵ 确认</span>
        <span>yihe-csu · studio index</span>
      </div>
    </div>
  </div>

  <!-- Hover Peek Paper Preview -->
  <div class="yp-peek" id="yp-peek" aria-hidden="true">
    <div class="yp-peek-thumb"><img alt=""></div>
    <div class="yp-peek-body">
      <div class="yp-peek-meta"><span class="yp-peek-method"></span><span class="yp-peek-status"></span></div>
      <div class="yp-peek-title"></div>
      <div class="yp-peek-desc"></div>
    </div>
  </div>

  <!-- Floating Return & Back-to-Top Progress Dock -->
  <div class="yp-float-dock">
    <button type="button" class="yp-jump-back" id="yp-jump-back" data-jump-back aria-label="返回上一浏览位置">
      <span aria-hidden="true">←</span>
      <span class="yp-jump-back-label"></span>
    </button>
    <button type="button" class="yp-btt" id="yp-btt" data-btt data-magnetic aria-label="回到顶部">
      <svg class="yp-btt-ring" viewBox="0 0 44 44" aria-hidden="true">
        <circle class="yp-btt-track" cx="22" cy="22" r="20"/>
        <circle class="yp-btt-arc" cx="22" cy="22" r="20"/>
      </svg>
      <svg class="yp-btt-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m18 15-6-6-6 6"/></svg>
    </button>
  </div>

  <div class="yp-toast" id="yp-toast" role="status" aria-live="polite"><span class="yp-toast-dot" aria-hidden="true"></span><span class="yp-toast-text"></span></div>
  <div class="yp-cursor" aria-hidden="true"><div class="yp-cursor-ring"><span class="yp-cursor-label"></span></div></div>

  <script type="application/json" id="yp-figure-data">{json.dumps(figures_zh, ensure_ascii=False, separators=(',', ':'))}</script>
  <script type="application/json" id="yp-gallery-data">{json.dumps(gallery_zh, ensure_ascii=False, separators=(',', ':'))}</script>
  <script type="application/json" id="yp-backdrop-data">{json.dumps(backdrops, ensure_ascii=False, separators=(',', ':'))}</script>
  <script type="application/json" id="yp-i18n-data">{json.dumps(i18n_zh, ensure_ascii=False, separators=(',', ':'))}</script>
{script_tag}</div>
'''


def make_zh_shell(en_shell):
    zh_shell = en_shell
    zh_shell = zh_shell.replace('<html lang="en">', '<html lang="zh-CN">')
    zh_shell = zh_shell.replace(
        '<title>Yi He | Academic Profile</title>',
        '<title>何熠 (Yi He) | 学术主页</title>'
    )
    zh_shell = zh_shell.replace(
        '<link rel="canonical" href="https://yihe-csu.github.io/">',
        '<link rel="canonical" href="https://yihe-csu.github.io/zh.html">'
    )
    zh_shell = zh_shell.replace(
        'content="Yi He (何熠) — Ph.D. student at Central South University. Research in interpretable spatial transcriptomics, datacenter networks for distributed training, and open-source AI developer tools."',
        'content="何熠 (Yi He) — 中南大学博士研究生，研究方向涵盖可解释空间转录组学、分布式训练数据中心网络与开源 AI 开发工具。"'
    )
    zh_shell = zh_shell.replace(
        'content="Yi He (何熠) | Academic Profile"',
        'content="何熠 (Yi He) | 学术主页"'
    )
    zh_shell = zh_shell.replace(
        'content="https://yihe-csu.github.io/"',
        'content="https://yihe-csu.github.io/zh.html"'
    )
    zh_shell = zh_shell.replace(
        'family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap',
        'family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@400;600&display=swap'
    )
    return zh_shell


def refresh_manifest():
    files = []
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith('.git/') or rel.startswith('_local/') or rel == 'MANIFEST.json':
            continue
        data = p.read_bytes()
        files.append({
            'path': rel,
            'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest(),
        })
    out = {
        'snapshot_date': date.today().isoformat(),
        'local_review_directory_excluded': '_local/',
        'files': files,
    }
    (ROOT / 'MANIFEST.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def minify_css_safe(css_text):
    no_comments = re.sub(r'/\*[\s\S]*?\*/', '', css_text)
    lines = [line.strip() for line in no_comments.splitlines() if line.strip()]
    return '\n'.join(lines) + '\n'


studio_css = (ROOT / 'source/studio.css').read_text(encoding='utf-8')
studio_js = (ROOT / 'source/studio.js').read_text(encoding='utf-8')

if INLINE_ASSETS:
    css_link_html = ''
    js_tag_html = ''
else:
    css_dist = minify_css_safe(studio_css)
    css_hash = hashlib.sha256(css_dist.encode('utf-8')).hexdigest()[:8]
    js_hash = hashlib.sha256(studio_js.encode('utf-8')).hexdigest()[:8]
    (ROOT / 'assets/studio.css').write_text(css_dist, encoding='utf-8', newline='\n')
    (ROOT / 'assets/studio.js').write_text(studio_js, encoding='utf-8', newline='\n')
    css_link_html = f'  <link rel="stylesheet" href="./assets/studio.css?v={css_hash}">'
    js_tag_html = f'  <script src="./assets/studio.js?v={js_hash}" defer></script>'

# Build EN
figures_en = build_figures(labels_en)
backdrops = build_backdrops()
spatial_en, network_en = render_papers('en')
timeline_en, patents_en, gallery_en = render_activities_and_patents('en')
news_en, software_en, tools_en = render_site_sections('en')
template = (ROOT / 'source/profile-template.html').read_text(encoding='utf-8')
if INLINE_ASSETS:
    template = template.replace('./assets/portrait.webp', asset_src('portrait.webp'))
    template = template.replace('./assets/portrait-dark.webp', asset_src('portrait-dark.webp'))
    template = template.replace('<!--STUDIO_CSS-->', studio_css).replace('<!--STUDIO_JS-->', studio_js)
else:
    template = template.replace('  <style><!--STUDIO_CSS--></style>\n', '').replace('  <script><!--STUDIO_JS--></script>\n', '')
output_en = (
    template
    .replace('<!--RECENT_UPDATES-->', news_en)
    .replace('<!--SPATIAL_PAPERS-->', spatial_en)
    .replace('<!--NETWORK_PAPERS-->', network_en)
    .replace('<!--SOFTWARE_ROWS-->', software_en)
    .replace('<!--TOOLS_CARDS-->', tools_en)
    .replace('<!--ACTIVITIES_TIMELINE-->', timeline_en)
    .replace('<!--PATENTS_GRID-->', patents_en)
    .replace('<!--FIGURE_DATA-->', json.dumps(figures_en, ensure_ascii=False, separators=(',', ':')))
    .replace('<!--GALLERY_DATA-->', json.dumps(gallery_en, ensure_ascii=False, separators=(',', ':')))
    .replace('<!--BACKDROP_DATA-->', json.dumps(backdrops, ensure_ascii=False, separators=(',', ':')))
    .replace('<!--I18N_DATA-->', json.dumps(i18n_en, ensure_ascii=False, separators=(',', ':')))
)
assert '<!doctype' not in output_en.lower() and '<html' not in output_en.lower()
assert '<!--RECENT_UPDATES-->' not in output_en
assert '<!--SOFTWARE_ROWS-->' not in output_en
assert '<!--TOOLS_CARDS-->' not in output_en
assert '<!--SPATIAL_PAPERS-->' not in output_en
assert '<!--ACTIVITIES_TIMELINE-->' not in output_en
assert '<!--PATENTS_GRID-->' not in output_en
assert '<!--BACKDROP_DATA-->' not in output_en
assert '<!--STUDIO_CSS-->' not in output_en
assert '<!--STUDIO_JS-->' not in output_en
assert output_en.count('data-paper="') == 12
assert output_en.count('class="yp-tl-item"') == 5
assert output_en.count('class="yp-patent-card') == 6

# Build ZH
figures_zh = build_figures(labels_zh)
spatial_zh, network_zh = render_papers('zh')
timeline_zh, patents_zh, gallery_zh = render_activities_and_patents('zh')
news_zh, software_zh, tools_zh = render_site_sections('zh')
output_zh = build_zh_fragment(studio_css, studio_js, spatial_zh, network_zh, figures_zh, timeline_zh, patents_zh, gallery_zh, backdrops, news_zh, software_zh, tools_zh)
assert output_zh.count('data-paper="') == 12
assert output_zh.count('class="yp-tl-item"') == 5
assert output_zh.count('class="yp-patent-card') == 6

local = ROOT / '_local'
local.mkdir(exist_ok=True)
(local / 'profile-fragment.html').write_text(output_en, encoding='utf-8', newline='\n')
(local / 'profile-fragment-zh.html').write_text(output_zh, encoding='utf-8', newline='\n')

shell_en = (
    (ROOT / 'source/page-shell.html')
    .read_text(encoding='utf-8')
    .replace('<!--STUDIO_CSS_LINK-->', css_link_html)
    .replace('<!--STUDIO_JS_TAG-->', js_tag_html)
)
shell_zh = make_zh_shell(shell_en)
doc_en = shell_en.replace('<!--PROFILE_FRAGMENT-->', output_en)
doc_zh = shell_zh.replace('<!--PROFILE_FRAGMENT-->', output_zh)

(ROOT / 'index.html').write_text(doc_en, encoding='utf-8', newline='\n')
(ROOT / 'zh.html').write_text(doc_zh, encoding='utf-8', newline='\n')

if UPDATE_MANIFEST:
    refresh_manifest()

print(json.dumps({
    'inline_assets': INLINE_ASSETS,
    'manifest_updated': UPDATE_MANIFEST,
    'index_bytes': len(doc_en.encode('utf-8')),
    'zh_bytes': len(doc_zh.encode('utf-8')),
    'paper_entries': 12,
    'bibtex_entries': output_en.count('data-toggle-bib="'),
    'figure_pairs': len(figures_en),
    'conferences': 5,
    'patents': 6,
    'activity_gallery_items': len(gallery_en),
}, ensure_ascii=False))
