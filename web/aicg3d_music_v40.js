// comfyui-AICG3D-Music · ② 歌词与提示台 界面层 v40（推倒重写）
//
// v39 的病根（本轮复盘）：
//   布局全靠「一次性定时补挂 + 内联样式标记」，而节点 2.0 的 Vue 行树随时会
//   整体重渲染（开关设置、切换工作流、缩放、拖拽……）。重渲染一发生，
//   dataset 标记和内联样式全部丢失；30 秒补挂窗口一过就没人管了。
//   → 用户看到的就是：开关节点 2.0 就变样、拖大节点底部一片空白、缩放回弹。
//
// v40 的架构决定：**常驻 MutationObserver + 幂等重挂**。
//   - Vue 每次重渲染都会产生 DOM mutation，观察器（去抖 120ms）随即触发 sweep；
//   - sweep 对每个受管节点执行 ensureUI：布局标记、内联样式、段落胶囊全部重贴；
//   - 所有写入都「值相同就跳过」，收敛后零写入、零 mutation，绝无死循环；
//   - 拖拽缩放仍完全交给前端原生 growable region 机制（v39 已定案，不动）。
// 结果：不管 Vue 重渲染多少次，布局永远在 ~120ms 内自动贴回，不再有过期问题。
//
// 保留 v39 的正确决策：DOM 查找圈定本节点内、小框对齐 62px 卡片下限、
// 胶囊条内嵌歌词卡片底部（独立行会吃光富余高度）、不轮询改 node.size。
import { app } from "../../scripts/app.js";

const CHIPS = [
    ["主歌", "[Verse]"],
    ["副歌", "[Chorus]"],
    ["预副歌", "[Pre-Chorus]"],
    ["桥段", "[Bridge]"],
    ["钩子", "[Hook]"],
    ["尾声", "[Outro]"],
    ["间奏", "[Interlude]"],
    ["器乐", "[Instrumental]"],
];

const NODE_NAME = "AICG3D_MusicPrompt";

const H_LYRIC = 300;   // 歌词框内容高度（初始值；2.0 下该行随节点高度伸缩）
const H_SMALL = 38;    // 补充/排除内容高度（38+24=62，正好等于 2.0 卡片硬性下限）
const PAD_OLD = 6;     // 老渲染：卡片高 - 输入框高
const PAD_NEW = 24;    // 节点 2.0：行内表头高度（h-6 = 24px）

/* ------------------------------------------------------------------ 基础 */

function widgetOf(node, name) {
    return (node.widgets || []).find((w) => w.name === name);
}

function redraw(node) {
    node.setDirtyCanvas?.(true, true);
    app.graph?.setDirtyCanvas?.(true, true);
}

// 节点 2.0 里每个节点的 DOM 根都带 data-node-id；老渲染没有。这就是两种
// 渲染最可靠的判据 —— 直接看 DOM 事实，而不是猜设置值。
function nodeRoot(node) {
    try {
        return document.querySelector(`.lg-node[data-node-id="${node.id}"]`) || null;
    } catch (e) { return null; }
}

// 只在本节点范围内找 textarea。绝不扫全文档。
function taFor(node, name) {
    const w = widgetOf(node, name);
    // 老渲染直连；节点 2.0 的 widget 可能挂着已脱离文档的 inputEl，必须验证 isConnected
    if (w && w.inputEl instanceof HTMLTextAreaElement && w.inputEl.isConnected) return w.inputEl;
    const root = nodeRoot(node);
    if (!root) return null;
    const list = Array.from(root.querySelectorAll("textarea"));
    if (list.length === 0) return null;
    // 1) 节点 2.0：标签收进 placeholder
    for (const ta of list) {
        if ((ta.placeholder || "").trim() === name) return ta;
    }
    // 2) 卡片内的 label 文本
    for (const ta of list) {
        const card = ta.closest('[data-part="widget-textarea"], .dom-widget') || ta.parentElement;
        const label = card?.querySelector("label,span")?.textContent || "";
        if ((label || "").trim() === name) return ta;
    }
    // 3) 文档序兜底：② 节点内 textarea 顺序固定为 歌词/补充/排除
    const order = { "歌词": 0, "补充描述": 1, "排除描述": 2 }[name];
    return order == null ? null : (list[order] || null);
}

/* ------------------------------------------------ 控件初始高度 */

// computeSize 上报 __aicg3dH + __aicg3dPad（两套渲染的行高都由它决定）
function bindHeight(node, name, h, pad) {
    const w = widgetOf(node, name);
    if (!w) return;
    if (!w.__aicg3dBound) {
        w.__aicg3dBase = w.computeSize;          // 只存引用，不要重复包裹
        w.__aicg3dBound = true;
        w.computeSize = function (width) {
            const base = w.__aicg3dBase ? w.__aicg3dBase.call(w, width) : [width, h];
            const height = typeof w.__aicg3dH === "number" ? w.__aicg3dH : h;
            return [base && base[0] ? base[0] : width, Math.round(height + (w.__aicg3dPad ?? pad))];
        };
    }
    if (typeof w.__aicg3dH !== "number") w.__aicg3dH = h;
    w.__aicg3dPad = pad;
}

/* ------------------------------------------------ 节点 2.0：布局贴挂（幂等） */

// 歌词行 = 唯一弹性吸收行（CSS 注入一次；行由 sweep 打 data-aicg3d="lyric-row"）。
// 属性选择器是全局规则：Vue 重渲染后新元素一被打标立刻生效，无需重新注入。
let __cssInjected = false;
function injectLyricFlexCss() {
    if (__cssInjected) return;
    __cssInjected = true;
    const style = document.createElement("style");
    style.id = "aicg3d-music-lyric-flex";
    style.textContent =
        '[data-aicg3d="lyric-row"]{flex-grow:1 !important;flex-shrink:1 !important;' +
        "min-height:90px !important;}";
    document.head.appendChild(style);
}

// 幂等写样式：值相同就跳过（避免触发无意义的 mutation 回流）
function setStyle(el, k, v) {
    if (el && el.style[k] !== v) el.style[k] = v;
}

// 让歌词卡片吃满它所在那一行（卡片 size-full flex-col，textarea flex-1）。
// 全部写入幂等：Vue 重渲染丢了就重贴，没丢就一字节不动。
function stretchLyric2(node) {
    const ta = taFor(node, "歌词");
    if (!ta || !ta.isConnected) return false;
    if (ta.dataset.aicg3d !== "lyric") ta.dataset.aicg3d = "lyric";
    const card = ta.closest('[data-part="widget-textarea"]') || ta.parentElement;
    const cell = card?.parentElement;
    if (!card || !cell) return false;
    const row = cell.closest("[data-widget-name]");
    if (row && row.dataset.aicg3d !== "lyric-row") row.dataset.aicg3d = "lyric-row";
    injectLyricFlexCss();
    setStyle(cell, "alignSelf", "stretch");
    setStyle(cell, "height", "100%");
    setStyle(cell, "minHeight", "100%");
    setStyle(card, "height", "100%");
    setStyle(card, "minHeight", "0");
    setStyle(ta, "height", "auto");
    return row?.dataset.aicg3d === "lyric-row" && card.style.height === "100%";
}

/* ------------------------------------------------ 段落胶囊 */

// 往歌词框光标处插入 [Verse] 等（写 DOM → input 事件 → 同步 widget）
function insertAtCursor(node, text) {
    const w = widgetOf(node, "歌词");
    if (!w) return;
    const el = taFor(node, "歌词");
    if (el && el.isConnected) {
        const value = el.value || "";
        const start = typeof el.selectionStart === "number" ? el.selectionStart : value.length;
        const end = typeof el.selectionEnd === "number" ? el.selectionEnd : value.length;
        const lead = start > 0 && value[start - 1] !== "\n" ? "\n" : "";
        const block = lead + text + "\n";
        const next = value.slice(0, start) + block + value.slice(end);
        el.value = next;
        el.dispatchEvent(new Event("input", { bubbles: true }));
        w.value = next;
        try {
            el.focus();
            el.setSelectionRange(start + block.length, start + block.length);
        } catch (e) { /* ignore */ }
    } else {
        w.value = String(w.value || "") + "\n" + text + "\n";
    }
    redraw(node);
}

// 构造胶囊条元素（两种渲染共用）
function chipBar(node) {
    const wrap = document.createElement("div");
    wrap.style.cssText =
        "display:flex;flex-wrap:nowrap;align-items:center;gap:4px;width:100%;height:26px;" +
        "padding:2px 2px 4px 2px;overflow:hidden;box-sizing:border-box;flex:0 0 auto;";
    for (const [text, tag] of CHIPS) {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.textContent = text;
        chip.title = "插入 " + tag;
        chip.style.cssText =
            "flex:1 1 0;min-width:0;font-size:10px;line-height:1;padding:4px 0;border-radius:4px;" +
            "border:1px solid var(--border-color,#4e4e4e);background:var(--comfy-input-bg,#222);" +
            "color:var(--input-text,#ddd);cursor:pointer;user-select:none;white-space:nowrap;";
        chip.onclick = (e) => { e.preventDefault(); e.stopPropagation(); insertAtCursor(node, tag); };
        wrap.appendChild(chip);
    }
    return wrap;
}

// 老渲染：胶囊作为独立 DOM widget 行注册
function buildChipRow(node) {
    if ((node.widgets || []).some((w) => w.name === "段落芯片")) return;
    try {
        node.addDOMWidget("段落芯片", "AICG3D_CHIPS", chipBar(node), {
            serialize: false,
            hideOnZoom: false,
            getValue: () => "",
            setValue: () => {},
        });
    } catch (e) { /* 老前端忽略 */ }
}

// 节点 2.0：胶囊条内嵌进歌词卡片底部（独立 DOM widget 行会吃光富余高度）。
// 幂等：胶囊条还在且连着文档就一字节不动；被 Vue 重渲染冲掉了就重新插入。
function embedChips2(node) {
    const ta = taFor(node, "歌词");
    const card = ta?.closest('[data-part="widget-textarea"]');
    if (!card) return false;
    let bar = card.querySelector('div[data-aicg3d="chips"]');
    if (!bar) {
        bar = chipBar(node);
        bar.dataset.aicg3d = "chips";
        card.appendChild(bar);
    }
    return bar.isConnected && card.contains(bar);
}

// 2.0 下若误注册过独立胶囊行（检测竞态兜底），把它摘掉
function removeChipRow(node) {
    const ws = node.widgets || [];
    const i = ws.findIndex((w) => w.name === "段落芯片");
    if (i >= 0) {
        try { node.removeWidget?.(ws[i]); } catch (e) { ws.splice(i, 1); }
    }
}

/* ------------------------------------------------ 常驻观察器（v40 核心） */

const managed = new Set();

// 对单个节点按当前渲染模式贴挂正确的界面。可无限次重复调用，结果一致。
function ensureUI(node) {
    if (!nodeRoot(node)) {
        // 老渲染：胶囊行在 onNodeCreated 时已注册，这里兜底补一次
        buildChipRow(node);
        return;
    }
    // 节点 2.0：行高换算用 2.0 表头高度；贴歌词行；贴胶囊条；清掉误注册的独立行
    for (const name of ["歌词", "补充描述", "排除描述"]) {
        const w = widgetOf(node, name);
        if (w && w.__aicg3dPad !== PAD_NEW) w.__aicg3dPad = PAD_NEW;
    }
    removeChipRow(node);
    stretchLyric2(node);
    embedChips2(node);
}

let sweepQueued = false;
function sweep() {
    sweepQueued = false;
    for (const node of [...managed]) {
        if (!node.graph) { managed.delete(node); continue; }   // 节点已删除
        try { ensureUI(node); } catch (e) { /* 单节点失败不影响其它 */ }
    }
}

function requestSweep() {
    if (sweepQueued) return;
    sweepQueued = true;
    setTimeout(sweep, 120);   // 去抖：Vue 批量重渲染只贴一次
}

let observerInstalled = false;
function installObserver() {
    if (observerInstalled) return;
    observerInstalled = true;
    const obs = new MutationObserver(requestSweep);
    obs.observe(document.body, { childList: true, subtree: true });
}

/* ------------------------------------------------ 注册 */

app.registerExtension({
    name: "AICG3D.Music.UI",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData?.name !== NODE_NAME) return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            const out = onNodeCreated?.apply(this, arguments);
            const node = this;

            // 初始高度两套渲染都先按各自 pad 声明；
            // 渲染模式以 DOM 事实为准，ensureUI 兜底纠正。
            const n2 = nodeRoot(node) !== null;
            const pad = n2 ? PAD_NEW : PAD_OLD;
            bindHeight(node, "歌词", H_LYRIC, pad);
            bindHeight(node, "补充描述", H_SMALL, pad);
            bindHeight(node, "排除描述", H_SMALL, pad);
            if (!n2) buildChipRow(node);

            // v40 核心：进入常驻观察。此后 Vue 任何重渲染都会在 ~120ms 内
            // 自动把布局贴回，开关节点 2.0 / 缩放画布 / 拖拽节点都不再散架。
            managed.add(node);
            installObserver();
            setTimeout(() => { try { ensureUI(node); } catch (e) { /* ignore */ } }, 300);

            const parentConfigure = node.onConfigure;
            node.onConfigure = function () {
                const r = parentConfigure?.apply(this, arguments);
                setTimeout(() => { try { ensureUI(node); } catch (e) { /* ignore */ } }, 100);
                return r;
            };
            return out;
        };
    },
});
