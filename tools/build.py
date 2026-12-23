#!/usr/bin/env python3
"""Generate words.json, batch plan, prompt files and museum index.html.
Repo root = parent of tools/. Prompt/plan files go to ../_plan (not deployed
if .gitignore covers it; we keep them out of the repo by writing to
workspace/goals/120/hidden_files when run from this workspace)."""
import json, os, pathlib

WORDS = "爱 安 被 倍 本 鄙 兵 病 察 朝 曾 乘 诚 除 辞 次 从 殆 当 道 得 度 非 复 负 盖 故 固 顾 归 国 过 何 恨 胡 患 或 疾 及 即 既 假 间 见 解 就 举 绝 堪 克 类 怜 弥 莫 内 期 奇 迁 请 穷 去 劝 却 如 若 善 少 涉 胜 识 使 是 适 书 孰 属 数 率 说 私 素 汤 涕 徒 亡 王 望 恶 微 悉 相 谢 信 兴 行 幸 修 徐 许 阳 要 宜 遗 贻 易 阴 右 再 造 知 致 质 治 诸 贼 族 卒 走 左 坐".split()
PINYIN = "ai an bei bei ben bi bing bing cha chao ceng cheng cheng chu ci ci cong dai dang dao de du fei fu fu gai gu gu gu gui guo guo he hen hu huan huo ji ji ji ji jia jian jian jie jiu ju jue kan ke lei lian mi mo nei qi qi qian qing qiong qu quan que ru ruo shan shao she sheng shi shi shi shi shu shu shu shu shuai shuo si su tang ti tu wang wang wang e wei xi xiang xie xin xing xing xing xiu xu xu yang yao yi yi yi yi yin you zai zao zhi zhi zhi zhi zhu zei zu zu zou zuo zuo".split()
assert len(WORDS) == 120 and len(PINYIN) == 120, (len(WORDS), len(PINYIN))

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAN = pathlib.Path(os.environ.get("PLAN_DIR", ROOT / "_plan"))
PLAN.mkdir(parents=True, exist_ok=True)
(PLAN / "prompts").mkdir(exist_ok=True)

entries = []
for i, (w, py) in enumerate(zip(WORDS, PINYIN), 1):
    fname = f"{i:02d}-{py}.html"
    entries.append({"no": i, "word": w, "pinyin": py, "file": f"words/{fname}",
                    "done": (ROOT / "words" / fname).exists()})

rest = [e for e in entries if e["word"] != "兵"]
batches = [rest[i:i+5] for i in range(0, len(rest), 5)]
assert len(batches) == 24 and len(batches[-1]) == 4

(ROOT / "words.json").write_text(json.dumps(
    {"total": 120, "done": sum(e["done"] for e in entries), "words": entries},
    ensure_ascii=False, indent=1), encoding="utf-8")

plan = ["# 文言实词博物馆 · 24组计划", "",
        "每组5个Gemini Task窗口并行（一词一窗）→ 回收校验 → 部署GitHub Pages → 删除该组5个Gemini对话 → 下一组。",
        "“兵”(07-bing.html)为用户提供的样板，最后并入；本地已暂存。", ""]
for bi, b in enumerate(batches, 1):
    plan.append(f"- 第{bi}组: " + "、".join(f"{e['word']}({e['no']:02d}-{e['pinyin']})" for e in b))
(PLAN / "PLAN.md").write_text("\n".join(plan) + "\n", encoding="utf-8")

TEMPLATE = """你是一位兼具古汉语功底与顶级前端设计能力的设计师。请为高中文言实词「{word}」制作一个与样板《文言实词视觉剧场 · 兵》同一模式、同一视觉系统的单文件 HTML 互动网页。只输出/生成这一个文件，文件名必须是 {fname}。

【这个词】
- 实词：{word}（拼音 {pinyin}，在高考120实词中编号 {no:02d}，页眉写 ARCHIVE · {no:02d} // {pinyin_upper}）
- 义项线索（请按高中120实词的通行义项核对、增删，宁缺毋滥）：{hints}
- 例句必须出自高中教材经典篇目或广为人知的古籍原文，逐字准确，注明出处；不确定的例句不要编造，换确定的。译文准确，目标词在原句和译文中都要高亮。

【样板模式（兵）——结构照此，内容换成「{word}」】
1. PROLOGUE · 破局 · 望文生义陷阱：一句含「{word}」的经典原文开场，点出现代汉语直觉理解为什么讲不通（像样板里“总不能把士兵融了铸成铜人”那样一句带钩子的话），引出必须回到造字本源。原句中难词做成金色虚线可点击词，点开古义小卡。
2. ACT I · 溯源 · 象形/构形解字：拆解「{word}」的字形构件（甲骨/金文/小篆意象、偏旁本义），落到本义，并说明所有引申义由此展开。构形说法须有依据，不确定的标注为意象解读，不要编造甲骨文考证结论。
3. 每个核心义项一幕（共4–6幕，按本义→引申→抽象/活用排列）：幕标题含义项类型与引申路径箭头（如 借代引申：兵器──执器之人──▶士兵/军队）；每幕2个例句（原文+译文+出处），并给一句判定技巧/语境信号。古今异义、通假、词类活用若是该词考点，必须单独成幕并标“高考高频考点”。
4. FINALE · 语境试炼 · 印鉴断义：5道题，每题一句含「{word}」的原文（尽量不用前面用过的句子），5个青铜印鉴式义项选项，点选即判对错并显示译文与出处，计分，结尾“五义贯通 · 印鉴已成”式完成页，可再试一次/重温全剧。答案必须唯一且正确。
5. 语义星链总览：弹窗列出全部剧幕节点（编号+义项+代表例句），点击直达对应幕。
6. 古义词库 · 随身笺：25个本页出现过的难词，含拼音、古义、分类标签（古今异义/通假借代/高频实词/虚词副词），可筛选、收藏（星标）、自测遮罩，进度“已查阅 n / 25”存 localStorage。

【视觉与交互——与样板一致】
- 黑曜石底色 #0B0C0E、鎏金 #D4AF37/#E8C96F、朱砂 #D94A38、宣纸 #EAE3D2、铜绿点缀；Noto Serif SC 为主字体，JetBrains Mono 做英文/编号元信息。
- 全屏 Canvas 粒子背景，粒子母题要贴合「{word}」的本义意象（不要套用兵的刀光/火星），另加胶片颗粒与暗角；玻璃拟态黑曜石卡片、金箔渐变大字、朱砂印章元素。
- 顶部栏：大字「{word}」+“文言实词视觉剧场”+编号；按钮：自动放映、白话译文开关、词库、星链总览、显示/隐藏界面(H)。
- 底部：上一幕/下一幕、幕点指示、进度；支持键盘 ←/→/空格、触摸滑动、点击难词弹古义卡；场景切换有淡入上浮动画；WebAudio 合成轻音效（鼓/磬/印章声一类，与意象贴合），只在用户交互后发声。
- 移动端优先适配：375px 宽不溢出、不遮挡，内容可滚动，按钮可点；桌面端同样完整。prefers-reduced-motion 时减弱动画。

【技术约束】
- 单个 HTML 文件，CSS/JS 全部内联；外部依赖只允许 Tailwind CDN 与 Google Fonts（Noto Serif SC、JetBrains Mono），不引用任何外部图片/音频/其他库。
- 无占位符、无 TODO、无 lorem；所有按钮、弹窗、测验、筛选、收藏都要真实可用；JS 无语法错误、无控制台报错；文件体积目标 70–120KB。
- 完成后自检一遍：每一幕能到达、测验5题答案正确、词库25词齐全、译文开关有效、手机宽度不溢出。最后只交付 {fname} 这一个文件，并用三五句话说明义项安排与自检结果。
"""

HINTS = {
 "爱": "喜爱；爱护；爱惜、吝惜（不爱珍器重宝）；通“薆”，隐藏（爱而不见）",
 "安": "安定、安稳；安抚、使……安定；安身、养生（衣食所安）；疑问代词，怎么、哪里（燕雀安知鸿鹄之志／沛公安在）",
 "被": "通“披”，穿、披上；覆盖；遭受、蒙受；表被动（被……）",
 "倍": "加倍、一倍；更加（每逢佳节倍思亲）；通“背”，违背、背叛",
 "本": "草木的根；根本、基础；本来、原本；推究、探求本源；奏本/本钱等引申按教材取舍",
}
for bi, b in enumerate(batches, 1):
    for e in b:
        prompt = TEMPLATE.format(word=e["word"], pinyin=e["pinyin"],
            pinyin_upper=e["pinyin"].upper(), no=e["no"],
            fname=f"{e['no']:02d}-{e['pinyin']}.html",
            hints=HINTS.get(e["word"], "按高中120实词通行义项：本义、引申义、古今异义/通假/词类活用（如有）"))
        (PLAN / "prompts" / f"batch{bi:02d}-{e['no']:02d}-{e['pinyin']}.txt").write_text(prompt, encoding="utf-8")

# ---- museum index ----
done = sum(e["done"] for e in entries)
cards = "\n".join(
    f'<a class="card{" done" if e["done"] else " pending"}" href="{e["file"] if e["done"] else "#"}" '
    f'data-word="{e["word"]}" data-pinyin="{e["pinyin"]}" data-no="{e["no"]}">'
    f'<span class="no">{e["no"]:02d}</span><span class="zi">{e["word"]}</span>'
    f'<span class="py">{e["pinyin"]}</span>'
    f'<span class="st">{"入馆" if e["done"] else "筹备中"}</span></a>'
    for e in entries)
index = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>文言实词博物馆 · 高考120实词</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700;900&family=JetBrains+Mono:wght@300;400&display=swap" rel="stylesheet">
<style>
:root{{--obsidian:#0B0C0E;--gold:#D4AF37;--gold-b:#E8C96F;--cinnabar:#D94A38;--parchment:#EAE3D2;--muted:#9a937f}}
*{{box-sizing:border-box}}html,body{{margin:0;background:var(--obsidian);color:var(--parchment);font-family:"Noto Serif SC","Songti SC",serif}}
body{{min-height:100vh;background:radial-gradient(circle at 50% -10%,#1d1a10 0,transparent 55%),var(--obsidian)}}
header{{text-align:center;padding:3.2rem 1.2rem 1.4rem}}
.eyebrow{{font-family:"JetBrains Mono",monospace;letter-spacing:.35em;font-size:.72rem;color:var(--gold)}}
h1{{font-size:clamp(2.2rem,7vw,3.6rem);margin:.5rem 0 .3rem;font-weight:900;background:linear-gradient(135deg,#F5E1A4,#D4AF37 45%,#9B7832 80%,#E5C158);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}
.sub{{color:var(--muted);font-size:.95rem}}
.seal{{display:inline-block;background:var(--cinnabar);color:#fff;border-radius:.35rem;padding:.15rem .5rem;font-weight:700;transform:rotate(-3deg);margin-left:.4rem;font-size:.85rem}}
.bar-wrap{{max-width:720px;margin:1.4rem auto 0;padding:0 1.2rem}}
.bar{{height:6px;border:1px solid rgba(212,175,55,.35);border-radius:99px;overflow:hidden}}
.bar i{{display:block;height:100%;width:{done/120*100:.1f}%;background:linear-gradient(90deg,#8C6D32,var(--gold-b))}}
.bar-txt{{display:flex;justify-content:space-between;font-family:"JetBrains Mono",monospace;font-size:.75rem;color:var(--muted);margin-top:.45rem}}
.tools{{max-width:1100px;margin:1.6rem auto 0;padding:0 1.2rem;display:flex;gap:.7rem;flex-wrap:wrap;justify-content:center}}
input{{background:#141519;border:1px solid rgba(212,175,55,.35);color:var(--parchment);border-radius:99px;padding:.6rem 1.1rem;font-family:inherit;font-size:.95rem;min-width:min(320px,80vw);outline:none}}
input:focus{{border-color:var(--gold)}}
button{{background:transparent;border:1px solid rgba(212,175,55,.5);color:var(--gold-b);border-radius:99px;padding:.6rem 1.1rem;font-family:inherit;cursor:pointer}}
button:hover{{background:rgba(212,175,55,.12)}}
main{{max-width:1100px;margin:0 auto;padding:1.6rem 1.2rem 4rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:.8rem}}
.card{{position:relative;display:flex;flex-direction:column;align-items:center;gap:.15rem;padding:1.1rem .4rem .9rem;border:1px solid rgba(212,175,55,.22);border-radius:.9rem;background:linear-gradient(160deg,rgba(24,26,32,.75),rgba(12,13,17,.9));color:var(--parchment);text-decoration:none;transition:transform .25s,border-color .25s}}
.card.done:hover{{transform:translateY(-3px);border-color:var(--gold)}}
.card .no{{position:absolute;top:.5rem;left:.65rem;font-family:"JetBrains Mono",monospace;font-size:.65rem;color:var(--muted)}}
.card .zi{{font-size:2.1rem;font-weight:900;line-height:1.15}}
.card.done .zi{{background:linear-gradient(135deg,#F5E1A4,#D4AF37 55%,#9B7832);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}
.card .py{{font-family:"JetBrains Mono",monospace;font-size:.72rem;color:var(--muted)}}
.card .st{{font-size:.7rem;color:var(--gold);letter-spacing:.2em}}
.card.pending{{opacity:.38;pointer-events:none}}
.card.pending .st{{color:var(--muted)}}
.card.hide{{display:none}}
footer{{text-align:center;color:var(--muted);font-size:.8rem;padding:0 1rem 2.5rem}}
</style></head><body>
<header><div class="eyebrow">MUSEUM OF CLASSICAL CHINESE · 120</div>
<h1>文言实词博物馆<span class="seal">实词</span></h1>
<div class="sub">高考 120 个文言实词 · 一词一剧场：溯源、义项、语境试炼</div>
<div class="bar-wrap"><div class="bar"><i></i></div>
<div class="bar-txt"><span>已入馆 {done} / 120</span><span>{done/120*100:.0f}%</span></div></div></header>
<div class="tools"><input id="q" type="search" placeholder="搜汉字或拼音，如 兵 / bing">
<button id="rand" type="button">随机入馆</button><button id="only" type="button">只看已入馆</button></div>
<main><div class="grid" id="grid">
{cards}
</div></main>
<footer>每座剧场均为单文件互动网页 · 例句出自高中教材经典篇目与古籍原文</footer>
<script>
const cards=[...document.querySelectorAll('.card')];let only=false;
function apply(){{const q=document.getElementById('q').value.trim().toLowerCase();
cards.forEach(c=>{{const hit=!q||c.dataset.word.includes(q)||c.dataset.pinyin.includes(q);
c.classList.toggle('hide',!(hit&&(!only||c.classList.contains('done'))))}})}}
document.getElementById('q').addEventListener('input',apply);
document.getElementById('only').addEventListener('click',e=>{{only=!only;e.target.textContent=only?'显示全部':'只看已入馆';apply()}});
document.getElementById('rand').addEventListener('click',()=>{{const d=cards.filter(c=>c.classList.contains('done'));
if(d.length)location.href=d[Math.floor(Math.random()*d.length)].getAttribute('href')}});
</script></body></html>
"""
(ROOT / "index.html").write_text(index, encoding="utf-8")
(ROOT / "README.md").write_text(
    "# 文言实词博物馆\n\n高考120个文言实词互动剧场，一词一个单文件HTML。\n\n"
    f"进度：已入馆 {done}/120。\n\n在线访问：https://cegg04203-coder.github.io/wywsc/\n",
    encoding="utf-8")
print(f"done={done}/120 batches={len(batches)} plan={PLAN}")
print("batch1:", " ".join(e["word"] for e in batches[0]))
