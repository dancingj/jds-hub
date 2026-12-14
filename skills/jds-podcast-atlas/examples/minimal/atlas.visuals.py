# -*- coding: utf-8 -*-
"""最小样例图模块：V = {key: (标题, 图注, SVG)}

真实项目可用 scripts/visuals_helper.py 里的 _tb / _arrow / _dot / _node，
或直接手写 SVG；只允许使用 CSS 已定义的语义类（见 references/visual-rules.md）。
"""
V = {}

V["overview"] = ("全场主线：一句话怎么走到另一句话",
 "图注要能独立于图成立：先说这张图是什么结构，再点出读法。本图演示四段因果链，真实项目里每一框都应写判断 + 依据两行。",
 '''<svg viewBox="0 0 860 210" role="img" aria-label="四段因果链示意">
<rect class="vb" x="12" y="42" width="188" height="96" rx="10"/>
<text class="vth" x="28" y="70">① 旧办法瓶颈</text>
<text class="vts" x="28" y="93">服务更多人 → 更复杂</text>
<text class="vts" x="28" y="112">老用户嫌乱，新用户不学</text>
<text class="vacc" x="28" y="133">「只能把菜都摆出来」</text>
<path class="vln" d="M200,90 L221,90"/><path class="varr" d="M219,86 L228,90 L219,94 Z"/>
<rect class="vb" x="228" y="42" width="188" height="96" rx="10"/>
<text class="vth" x="244" y="70">② 理解意图</text>
<text class="vts" x="244" y="93">从数据学分布</text>
<text class="vts" x="244" y="112">泛化取代人工定义</text>
<path class="vln" d="M416,90 L437,90"/><path class="varr" d="M435,86 L444,90 L435,94 Z"/>
<rect class="vba" x="444" y="42" width="188" height="96" rx="10"/>
<text class="vth" x="460" y="70">③ 以人为中心</text>
<text class="vts" x="460" y="93">长期了解一个人</text>
<text class="vts" x="460" y="112">服务方式由生活决定</text>
<path class="vln" d="M632,90 L653,90"/><path class="varr" d="M651,86 L660,90 L651,94 Z"/>
<rect class="vb" x="660" y="42" width="188" height="96" rx="10"/>
<text class="vth" x="676" y="70">④ 直连能力</text>
<text class="vts" x="676" y="93">不必靠平台聚拢</text>
<text class="vts" x="676" y="112">连到具体履约主体</text>
<text class="vts" x="20" y="182">读法：左右顺序即访谈推进顺序；每一段都是下一段的前提，不是并列的四个话题。</text>
</svg>''')

V["timeline"] = ("时间线：交替上下标注，避免打架",
 "演示时间线的坐标规则：节点统一在横轴上，标签年份与说明交替放在上下两侧，紧邻节点不会互相压住。",
 '''<svg viewBox="0 0 860 220" role="img" aria-label="时间线示意">
<path class="vln" d="M40,110 L820,110"/>
<circle class="vdot" cx="100" cy="110" r="5"/><text class="vts" x="100" y="134" text-anchor="middle">起点</text>
<text class="vtx" x="100" y="154" text-anchor="middle">旧办法成型</text>
<circle class="vdot" cx="330" cy="110" r="5"/><text class="vts" x="330" y="82" text-anchor="middle">转折</text>
<text class="vtx" x="330" y="62" text-anchor="middle">开始理解意图</text>
<circle class="vdot" cx="560" cy="110" r="5"/><text class="vts" x="560" y="134" text-anchor="middle">产品化</text>
<text class="vtx" x="560" y="154" text-anchor="middle">分层倒推工程</text>
<circle class="vdot" cx="790" cy="110" r="5"/><text class="vts" x="790" y="82" text-anchor="middle">现在</text>
<text class="vtx" x="790" y="62" text-anchor="middle">回到日常指标</text>
<text class="vts" x="20" y="198">读法：横轴不是精确刻度，只表示先后；真实项目里可换成真实年份与人数。</text>
</svg>''')

V["stack"] = ("分层堆叠：从下往上五层",
 "演示章首图：每一层是一个独立任务，右侧标注「谁负责」。注意不要留没有文字的空框。",
 '''<svg viewBox="0 0 860 300" role="img" aria-label="五层结构示意">
<rect class="vb" x="40" y="230" width="620" height="42" rx="8"/><text class="vth" x="56" y="256">第一层：产品定义</text>
<rect class="vb" x="40" y="182" width="620" height="42" rx="8"/><text class="vth" x="56" y="208">第二层：harness / 编排层</text>
<rect class="vb" x="40" y="134" width="620" height="42" rx="8"/><text class="vth" x="56" y="160">第三层：基础设施</text>
<rect class="vb" x="40" y="86" width="620" height="42" rx="8"/><text class="vth" x="56" y="112">第四层：交互层模型</text>
<rect class="vba" x="40" y="38" width="620" height="42" rx="8"/><text class="vth" x="56" y="64">第五层：调用外部大模型</text>
<text class="vts" x="690" y="60">各层分开融资</text>
<text class="vts" x="690" y="82">分段推进</text>
<text class="vts" x="40" y="290">读法：从下往上读，先定义问题，再决定要不要训练模型 —— 这是整张图的原则。</text>
</svg>''')

V["gui"] = ("对照双卡：重要性下降 ≠ 表达消失",
 "演示插在第 2 节之后的对照图：上下两块各自独立，互不重叠；这种「澄清误读」的图适合紧跟在概念讲完的位置。",
 '''<svg viewBox="0 0 860 250" role="img" aria-label="GUI 两层含义对照">
<text class="vth" x="20" y="28">会变的一层：操作系统「跟人打交道」的方式</text>
<rect class="vb" x="20" y="42" width="820" height="72" rx="10"/>
<text class="vts" x="38" y="68">过去靠窗口、按钮、菜单约束交互；AI 带来对话 / 语音 / 观察式交互后，这一层的重要性可能下降。</text>
<text class="vts" x="38" y="94">但底层的硬件适配、计算调度不会消失 ——「就像做安卓时不会把 Linux 内核丢掉」。</text>
<text class="vth" x="20" y="152">不会消失的一层：图形表达本身</text>
<rect class="vba" x="20" y="166" width="820" height="66" rx="10"/>
<text class="vts" x="38" y="192">日历的时间轴能让人第一秒就知道空档在哪，图形仍是人判断信息最高效的方式。</text>
<text class="vts" x="38" y="216">变化的是「展示什么、以什么形式」交给 AI 决定，而不是把图形一律删掉。</text>
</svg>''')
