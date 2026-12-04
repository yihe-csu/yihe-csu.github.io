from pathlib import Path
from html import escape
import json, base64, sys, re

ROOT = Path(__file__).resolve().parent.parent
INLINE_ASSETS = '--inline' in sys.argv
inventory = json.loads((ROOT / 'data/papers.json').read_text(encoding='utf-8'))
papers = {p['id']: p for p in inventory['papers']}
manifest = json.loads((ROOT / 'data/figures.json').read_text(encoding='utf-8'))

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
            'full': asset_src(m['full']),
        }
        if k in ['stedge', 'coprojnet']:
            figs[k]['thumb'] = asset_src(m['thumbnail'])
    return figs


def make_bibtex(k, p):
    status = p['status']
    if status not in ('Published', 'Accepted', 'Preprint'):
        return ''
    venue = p.get('venue') or ''
    year = p.get('year') or 2026
    authors_bib = ' and '.join(p['display_authors'])
    first_surname = p['display_authors'][0].split()[-1].lower()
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
    return ', '.join(escape(a).replace('Yi He', '<strong>Yi He</strong>') for a in p['display_authors'])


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

    # Keep original English paper title & authors intact in both versions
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
        linklabels = {'paper': '论文 ↗', 'code': '代码 ↗', 'docs': '文档 ↗', 'data': '数据 ↗', 'acceptance': '录用名单 ↗'}
        view_fig_label = '查看大图 ↗'
        enlarge_label = '放大 ↗'
        close_fig_label = '关闭大图 ×'
        copy_bib_label = '复制 BibTeX'
        summary_text = summaries_zh[k]
        topic_text = topics_zh[k]
        cap_label, cap_full = labels_zh[k]
    else:
        linklabels = {'paper': 'Paper ↗', 'code': 'Code ↗', 'docs': 'Docs ↗', 'data': 'Data ↗', 'acceptance': 'Acceptance ↗'}
        view_fig_label = 'View figure ↗'
        enlarge_label = 'Enlarge ↗'
        close_fig_label = 'Close figure ×'
        copy_bib_label = 'Copy BibTeX'
        summary_text = p['summary_en']
        topic_text = topics_en[k]
        cap_label, cap_full = labels_en[k]

    links = ''.join(
        f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{linklabels[key]}</a>'
        for key, url in p['public_links'].items() if key in linklabels
    )
    links += f'<button type="button" data-open-figure="{k}">{view_fig_label}</button>'

    bib = make_bibtex(k, p)
    bib_block = ''
    if bib:
        links += f'<button type="button" data-toggle-bib="{k}" aria-expanded="false">BibTeX</button>'
        bib_block = (
            f'<div class="yp-bibtex-box" id="yp-bib-{k}" hidden>'
            f'<div class="yp-bibtex-head"><span>BibTeX</span>'
            f'<button type="button" data-copy-bib="{k}">{copy_bib_label}</button></div>'
            f'<pre>{escape(bib)}</pre></div>'
        )

    relation = ''
    if p['relation']:
        if p['relation']['type'] == 'conference_version':
            other = p['relation']['journal_extension_id']
            rel_label = '期刊扩展版 ↓' if is_zh else 'Journal extension ↓'
        else:
            other = p['relation']['conference_version_id']
            rel_label = '会议版 ↑' if is_zh else 'Conference version ↑'
        rel_tail = f' · 属于 {p["family"]} 系列研究' if is_zh else f' · part of the {p["family"]} research series'
        relation = f'<p class="yp-relation"><a href="#yp-paper-{other}">{rel_label}</a>{rel_tail}</p>'

    aria_fig = f'放大查看 {escape(p["family"])} 研究配图' if is_zh else f'Enlarge {escape(p["family"])} research figure'
    return f'''<article class="yp-paper" id="yp-paper-{k}" data-paper="{k}" data-track="{p['track']}" data-status-group="{status_group}">
 <div class="yp-paper-meta"><span class="yp-method">{escape(name)}</span><span class="yp-status {cls}">{escape(display_status)}</span></div>
 <h3>{title}</h3>
 <p class="yp-authors">{authors_html(p)}</p><p class="yp-venue">{venue}</p>
 <div class="yp-paper-body"><figure><button type="button" class="yp-figure-button" data-open-figure="{k}" aria-label="{aria_fig}"><img data-paper-image="{k}" alt="{escape(cap_full)}"><span class="yp-expand" aria-hidden="true">{enlarge_label}</span></button><figcaption>{escape(cap_label)}</figcaption></figure>
 <div><p class="yp-summary">{escape(summary_text)}</p><p class="yp-topicline">{escape(topic_text)}</p><div class="yp-paper-links">{links}</div>{relation}</div></div>
 {bib_block}
 <div class="yp-expanded-figure" id="yp-full-{k}" data-figure-key="{k}" hidden>
 <div class="yp-dialog-head"><h3>{escape(cap_label)}</h3><button type="button" data-close-figure>{close_fig_label}</button></div>
 <img class="yp-dialog-image" alt="{escape(cap_full)}"><p class="yp-dialog-caption">{escape(cap_full)}</p></div>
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
        network += f'<div class="yp-subgroup-wrap"><div class="yp-subgroup">{escape(label)}</div>\n' + '\n'.join(render_article(k, lang) for k in keys) + '\n</div>\n'
    return spatial, network


def build_zh_fragment(style_block, script_block, spatial_zh, network_zh, figures_zh):
    script_zh = (
        script_block
        .replace("'Copied '+addr+' ✓'", "'已复制 '+addr+' ✓'")
        .replace("'BibTeX copied ✓'", "'BibTeX 已复制 ✓'")
    )
    return f'''<div id="yihe-academic-preview" data-theme="auto" data-lang="zh" aria-label="何熠 学术主页">
  {style_block}

  <div class="yp-stage">
    <header>
      <div class="yp-topline">
        <div class="yp-wordmark"><span class="yp-mark" aria-hidden="true"></span> yihe-csu / 学术主页</div>
        <div class="yp-top-controls">
          <div class="yp-lang-switch" aria-label="语言切换">
            <a href="./index.html" hreflang="en" lang="en">EN</a>
            <span class="is-current" aria-current="page">中文</span>
          </div>
          <div class="yp-appearance" role="group" aria-label="界面主题">
            <button type="button" data-theme-choice="auto" aria-pressed="true">自动</button>
            <button type="button" data-theme-choice="light" aria-pressed="false">浅色</button>
            <button type="button" data-theme-choice="dark" aria-pressed="false">深色</button>
          </div>
        </div>
      </div>

      <div class="yp-hero">
        <div>
          <p class="yp-eyebrow">计算方法与科研软件 · COMPUTATIONAL METHODS &amp; SOFTWARE</p>
          <h1 class="yp-name">何熠<span class="yp-en-sub" lang="en">Yi He</span></h1>
          <p class="yp-role">博士研究生 · 中南大学（Central South University）</p>
          <p class="yp-bio">致力于面向<strong>空间转录组学</strong>的可解释计算方法研究，涵盖组织空间域结构解析、过渡界面建模与神经元投射预测；同时研究面向分布式训练的<strong>数据中心网络</strong>与 RDMA 通信优化。</p>
          <div class="yp-socials">
            <a class="yp-link-primary" href="https://github.com/yihe-csu" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
            <a href="https://orcid.org/0009-0005-7430-428X" target="_blank" rel="noopener noreferrer">ORCID ↗</a>
            <button type="button" class="yp-copy-btn" data-copy-email="yihe_csu@csu.edu.cn" title="点击复制 yihe_csu@csu.edu.cn">yihe_csu@csu.edu.cn ⧉</button>
            <a href="#yp-contact">学术交流 ↓</a>
          </div>
        </div>

        <aside class="yp-hero-side" aria-label="个人照片与研究方向">
          <div class="yp-portrait-frame">
            <img class="yp-portrait" src="./assets/portrait.webp" alt="何熠个人照片" width="232" height="232">
          </div>
          <div class="yp-research-index">
            <div class="yp-track-item">
              <span class="yp-track-kicker">01 / 空间组学 · SPATIAL OMICS</span>
              <p class="yp-index-title">组织结构与细胞身份</p>
              <p class="yp-index-desc">空间域 · 过渡界面 · 神经元投射</p>
            </div>
            <div class="yp-track-item">
              <span class="yp-track-kicker">02 / 网络系统 · NETWORK SYSTEMS</span>
              <p class="yp-index-title">分布式训练通信优化</p>
              <p class="yp-index-desc">RDMA · 负载均衡 · 集合通信</p>
            </div>
          </div>
        </aside>
      </div>

      <nav class="yp-nav" aria-label="栏目导航">
        <a href="#yp-spatial"><span>01</span>空间组学</a>
        <a href="#yp-networks"><span>02</span>数据中心网络</a>
        <a href="#yp-software"><span>03</span>科研软件</a>
        <a href="#yp-tools"><span>04</span>AI 开发工具</a>
      </nav>
    </header>

    <main>
      <section class="yp-news" aria-label="近期动态">
        <div class="yp-news-head">近期动态</div>
        <ul class="yp-news-list">
          <li><span class="yp-news-date">12.04</span><span><strong>CoProjNet</strong> 代码、六份教程与配套数据已公开：<a href="https://github.com/yihe-csu/CoProjNet" target="_blank" rel="noopener noreferrer">代码</a> · <a href="https://coprojnet-tutorials.readthedocs.io/en/latest/" target="_blank" rel="noopener noreferrer">文档</a> · <a href="https://doi.org/10.6084/m9.figshare.35214241" target="_blank" rel="noopener noreferrer">数据</a>。</span></li>
          <li><span class="yp-news-date">2026</span><span><strong>SAGE</strong> 发表于 <em>Advanced Science</em> —— 面向空间转录组学的空间感知基因选择与双视图嵌入融合。</span></li>
          <li><span class="yp-news-date">2026</span><span><strong>CoLB</strong> 录用于 <em>ISPA 2026 (ANS Special Session)</em> —— 面向 RDMA 网络的集合通信感知负载均衡。</span></li>
          <li><span class="yp-news-date">2026</span><span><strong>stEDGE</strong> 预印本发布于 <em>bioRxiv</em>，同步开源代码与 ReadTheDocs 教程文档。</span></li>
          <li><span class="yp-news-date">2026</span><span>开源发布三款 Windows AI 编程效率工具：<strong>AgentBar</strong>、<strong>GravityHUD</strong> 与 <strong>CodexHUD</strong>。</span></li>
        </ul>
      </section>

      <div class="yp-filter-bar" role="group" aria-label="按论文状态筛选">
        <button type="button" class="yp-filter-btn" data-filter="all" aria-pressed="true">全部论文 (12)</button>
        <button type="button" class="yp-filter-btn" data-filter="published" aria-pressed="false">已发表与录用 (6)</button>
        <button type="button" class="yp-filter-btn" data-filter="inprogress" aria-pressed="false">预印本与在审 (6)</button>
      </div>

      <section class="yp-section" id="yp-spatial" aria-labelledby="yp-spatial-title">
        <div class="yp-section-head"><span class="yp-section-number">01</span><div><h2 id="yp-spatial-title">空间转录组学与计算生物学</h2><p class="yp-section-note">面向组织空间域、过渡界面与神经元投射的可解释计算建模（论文题目、作者与期刊保留英文原貌）。</p></div></div>
        <div>{spatial_zh}</div>
      </section>

      <section class="yp-section" id="yp-networks" aria-labelledby="yp-networks-title">
        <div class="yp-section-head"><span class="yp-section-number">02</span><div><h2 id="yp-networks-title">数据中心网络与分布式训练</h2><p class="yp-section-note">面向无损网络的 PFC 感知负载均衡、训练语义建模与同步敏感通信优化。</p></div></div>
        <div>{network_zh}</div>
      </section>

      <section class="yp-section" id="yp-software" aria-labelledby="yp-software-title">
        <div class="yp-section-head"><span class="yp-section-number">03</span><div><h2 id="yp-software-title">科研软件</h2><p class="yp-section-note">面向实际研究与分析场景的开源代码包与文档教程。</p></div></div>
        <div class="yp-software-list">
          <div class="yp-software-row">
            <a class="yp-software-name" href="https://github.com/yihe-csu/CoProjNet" target="_blank" rel="noopener noreferrer">CoProjNet</a>
            <div class="yp-software-main">
              <p class="yp-software-desc">神经元投射预测、空间映射与未测投射靶区的候选细胞定位。</p>
              <span class="yp-stack-tag">PyTorch · Spatial transcriptomics · ReadTheDocs</span>
            </div>
            <div class="yp-software-links"><a href="https://github.com/yihe-csu/CoProjNet" target="_blank" rel="noopener noreferrer">代码 ↗</a><a href="https://coprojnet-tutorials.readthedocs.io/en/latest/" target="_blank" rel="noopener noreferrer">文档 ↗</a><a href="https://doi.org/10.6084/m9.figshare.35214241" target="_blank" rel="noopener noreferrer">数据 ↗</a></div>
          </div>
          <div class="yp-software-row">
            <a class="yp-software-name" href="https://github.com/yihe-csu/SAGE" target="_blank" rel="noopener noreferrer">SAGE</a>
            <div class="yp-software-main">
              <p class="yp-software-desc">空间感知基因选择与双视图嵌入融合的空间域识别框架。</p>
              <span class="yp-stack-tag">PyTorch · GNN · Spatial Transcriptomics</span>
            </div>
            <div class="yp-software-links"><a href="https://github.com/yihe-csu/SAGE" target="_blank" rel="noopener noreferrer">代码 ↗</a></div>
          </div>
          <div class="yp-software-row">
            <a class="yp-software-name" href="https://github.com/yihe-csu/stEDGE" target="_blank" rel="noopener noreferrer">stEDGE</a>
            <div class="yp-software-main">
              <p class="yp-software-desc">边界引导的组织层级空间域与过渡界面多尺度重构工具。</p>
              <span class="yp-stack-tag">Python · Scanpy · ReadTheDocs</span>
            </div>
            <div class="yp-software-links"><a href="https://github.com/yihe-csu/stEDGE" target="_blank" rel="noopener noreferrer">代码 ↗</a><a href="https://stedge-tutorials.readthedocs.io/en/latest/" target="_blank" rel="noopener noreferrer">文档 ↗</a></div>
          </div>
          <div class="yp-software-row">
            <a class="yp-software-name" href="https://github.com/yihe-csu/NicheMap" target="_blank" rel="noopener noreferrer">NicheMap</a>
            <div class="yp-software-main">
              <p class="yp-software-desc">空间微环境（Spatial Niche）识别与细胞邻域分析工具。</p>
              <span class="yp-stack-tag">Python · Xenium · ReadTheDocs</span>
            </div>
            <div class="yp-software-links"><a href="https://github.com/yihe-csu/NicheMap" target="_blank" rel="noopener noreferrer">代码 ↗</a><a href="https://nichemap-tutorials.readthedocs.io/en/latest/" target="_blank" rel="noopener noreferrer">文档 ↗</a></div>
          </div>
        </div>
      </section>

      <section class="yp-section" id="yp-tools" aria-labelledby="yp-tools-title">
        <div class="yp-section-head"><span class="yp-section-number">04</span><div><h2 id="yp-tools-title">AI 开发工具</h2><p class="yp-section-note">围绕日常 AI 编程工作流打造的轻量级 Windows 原生桌面工具。</p></div></div>
        <div class="yp-tools">
          <article class="yp-tool"><div><p class="yp-tool-label">TASKBAR MONITOR · 任务栏监控</p><h3>AgentBar</h3><p>面向 Antigravity 与 Codex 的紧凑型任务栏监控条，实时呈现模型额度与任务状态。</p></div><div class="yp-tool-links"><a href="https://github.com/yihe-csu/AgentBar" target="_blank" rel="noopener noreferrer">代码 ↗</a><a href="https://github.com/yihe-csu/AgentBar/releases" target="_blank" rel="noopener noreferrer">发行版 ↗</a></div></article>
          <article class="yp-tool"><div><p class="yp-tool-label">ANTIGRAVITY COMPANION · 伴侣悬浮条</p><h3>GravityHUD</h3><p>面向 Antigravity 的轻量级标题栏 HUD，提供本地额度与用量可视化。</p></div><div class="yp-tool-links"><a href="https://github.com/yihe-csu/GravityHUD" target="_blank" rel="noopener noreferrer">代码 ↗</a><a href="https://github.com/yihe-csu/GravityHUD/releases" target="_blank" rel="noopener noreferrer">发行版 ↗</a></div></article>
          <article class="yp-tool"><div><p class="yp-tool-label">CODEX COMPANION · 伴侣悬浮条</p><h3>CodexHUD</h3><p>面向 Codex 的原生 Windows 监控 HUD，支持额度追踪与会话 Token 用量监测。</p></div><div class="yp-tool-links"><a href="https://github.com/yihe-csu/CodexHUD" target="_blank" rel="noopener noreferrer">代码 ↗</a><a href="https://github.com/yihe-csu/CodexHUD/releases" target="_blank" rel="noopener noreferrer">发行版 ↗</a></div></article>
        </div>
      </section>

      <section class="yp-contact" id="yp-contact" aria-labelledby="yp-contact-title">
        <div><h2 id="yp-contact-title">学术交流与合作</h2><p>欢迎围绕可解释空间转录组学、组织空间结构与神经元投射预测，以及面向分布式训练的 RDMA 网络与通信优化开展交流与合作。</p></div>
        <div class="yp-contact-links"><button type="button" class="yp-copy-btn" data-copy-email="yihe_csu@csu.edu.cn" title="点击复制邮箱">yihe_csu@csu.edu.cn ⧉</button><a href="https://github.com/yihe-csu" target="_blank" rel="noopener noreferrer">GitHub 主页 ↗</a><a href="https://orcid.org/0009-0005-7430-428X" target="_blank" rel="noopener noreferrer">ORCID 档案 ↗</a></div>
      </section>

      <details class="yp-activities"><summary>学术活动与部分发明专利记录</summary><p><strong>会议报告：</strong>IWQoS 2024 · ICPP 2023。</p><p><strong>发明专利记录：</strong>PFC 感知负载均衡、网内数据包循环转发及张量感知数据传输等方向，历史简历中已公开专利号包括 CN115022227B、CN115134308B 与 CN114938350B。</p></details>
    </main>

    <footer class="yp-footer"><span>何熠 · 中南大学</span><span>学术主页 · <a href="./index.html">English</a> · <a href="#yp-spatial">回到顶部 ↑</a></span></footer>
  </div>
  <div class="yp-toast" id="yp-toast" role="status" aria-live="polite"></div>

  <script type="application/json" id="yp-figure-data">{json.dumps(figures_zh, ensure_ascii=False, separators=(',', ':'))}</script>
  {script_zh}
</div>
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
    return zh_shell


# Build EN
figures_en = build_figures(labels_en)
spatial_en, network_en = render_papers('en')
template = (ROOT / 'source/profile-template.html').read_text(encoding='utf-8')
output_en = (
    template
    .replace('<!--SPATIAL_PAPERS-->', spatial_en)
    .replace('<!--NETWORK_PAPERS-->', network_en)
    .replace('<!--FIGURE_DATA-->', json.dumps(figures_en, ensure_ascii=False, separators=(',', ':')))
)
assert '<!doctype' not in output_en.lower() and '<html' not in output_en.lower()
assert '<!--SPATIAL_PAPERS-->' not in output_en
assert output_en.count('data-paper="') == 12

# Extract shared style & script from template for ZH
style_match = re.search(r'<style>.*?</style>', template, re.S)
script_match = re.search(r'<script>\s*\(\(\)=>.*?</script>', template, re.S)
assert style_match and script_match

# Build ZH
figures_zh = build_figures(labels_zh)
spatial_zh, network_zh = render_papers('zh')
output_zh = build_zh_fragment(style_match.group(0), script_match.group(0), spatial_zh, network_zh, figures_zh)
assert output_zh.count('data-paper="') == 12

local = ROOT / '_local'
local.mkdir(exist_ok=True)
(local / 'profile-fragment.html').write_text(output_en, encoding='utf-8', newline='\n')
(local / 'profile-fragment-zh.html').write_text(output_zh, encoding='utf-8', newline='\n')

shell_en = (ROOT / 'source/page-shell.html').read_text(encoding='utf-8')
shell_zh = make_zh_shell(shell_en)
doc_en = shell_en.replace('<!--PROFILE_FRAGMENT-->', output_en)
doc_zh = shell_zh.replace('<!--PROFILE_FRAGMENT-->', output_zh)

(ROOT / 'index.html').write_text(doc_en, encoding='utf-8', newline='\n')
(ROOT / 'zh.html').write_text(doc_zh, encoding='utf-8', newline='\n')

print(json.dumps({
    'inline_assets': INLINE_ASSETS,
    'index_bytes': len(doc_en.encode('utf-8')),
    'zh_bytes': len(doc_zh.encode('utf-8')),
    'paper_entries': 12,
    'bibtex_entries': output_en.count('data-toggle-bib="'),
    'figure_pairs': len(figures_en),
}, ensure_ascii=False))
