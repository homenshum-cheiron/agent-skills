import {
  Page, Section, Text, Callout, Table, Image, LinkCards, CodeBlock, Properties, Rows, useState, useEffect, useGrokTheme, type CSSProperties,
} from "grok/canvas";
import { useState as dfUseState, useEffect as dfUseEffect, useMemo as dfUseMemo, useRef as dfUseRef, useGrokTheme as dfUseTheme, type KeyboardEvent as DfKeyEvent, type MouseEvent as DfMouseEvent, type ReactNode as DfReact, type CSSProperties as DfCSS } from "grok/canvas";

// =====================================================================================
// PAGE KIT: PAPER STYLE (v1, Dec 9 2026). One file, paste into a canvas after the imports.
// Rules this kit enforces (from repeated layout feedback):
//   * narrow column (<Page width="column">), small body text, little prose
//   * ONE plain sentence at the top, then problem tabs, then the rest
//   * every chart/image is small (<= 1/2 column wide, <= 260 px tall) and sits in a numbered <Fig> with a caption
//   * metrics are nested lists (group > metric > today/after/change/source), never a stack of cards
//   * the requirement doc (ARD) is a mind-map list: root > sections > claims, status emoji, source at line end
//   * screenshots are cropped, boxed thumbnails in a carousel with a lightbox
//   * anything long is folded: <Section collapsible defaultOpen={false}>
// Needs these imports at the top of the canvas (see template.canvas.tsx):
//   import { Page, Section, Text, Image, useGrokTheme, ... } from "grok/canvas";
//   import { useState as dfUseState, useEffect as dfUseEffect, useMemo as dfUseMemo, useRef as dfUseRef,
//            useGrokTheme as dfUseTheme, type KeyboardEvent as DfKeyEvent, type MouseEvent as DfMouseEvent,
//            type ReactNode as DfReact, type CSSProperties as DfCSS } from "grok/canvas";
// Colour rule (learned the hard way): the canvas runtime re-colours literal SVG colours using a "page paper" guess.
// Inside <svg>, use the literal MS_INK for text and non-grey series colours for bars. Put legends in HTML, not SVG.
// =====================================================================================

// ---- kit: constants ----
const KIT_TERMS: Record<string, string> = {}; // optional: { "RRF": "Reciprocal rank fusion, merges two ranked lists" } gives dotted-underline hover help in PaperInline
const MS_INK = "#1B1B1B", MS_SLATE = "#6C8EBF", MS_RED = "#C21D2E", MS_BLUE = "#3B6FD4", MS_AMBER = "#E0A31A", MS_TEAL = "#2AA9A0", MS_GREEN = "#1E8E3E";

// ---- kit: problem tabs (one tab per problem; mount only the active tab's content) ----
type Prob = { id: string; icon: string; name: string; chip: string; statement: string; why: string; fix: string; lands: string; mark: string; markName: string };
function ProblemTabs({ probs, active, onPick, label }: { probs: Prob[]; active: string; onPick: (id: string) => void; label?: string }) {
  const theme = dfUseTheme();
  const onKey = (e: DfKeyEvent<HTMLButtonElement>, i: number) => {
    let j = -1;
    if (e.key === "ArrowRight" || e.key === "ArrowDown") j = (i + 1) % probs.length;
    else if (e.key === "ArrowLeft" || e.key === "ArrowUp") j = (i + probs.length - 1) % probs.length;
    else if (e.key === "Home") j = 0;
    else if (e.key === "End") j = probs.length - 1;
    if (j < 0) return;
    e.preventDefault();
    onPick(probs[j].id);
    const el = document.getElementById("ptab-" + probs[j].id);
    if (el) el.focus();
  };
  return (
    <div role="tablist" aria-label={label || "Problems, one tab each"} style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(118px, 1fr))", gap: 6, fontFamily: theme.font.family }}>
      {probs.map((p: Prob, i: number) => {
        const on = p.id === active;
        return (
          <button key={p.id} id={"ptab-" + p.id} type="button" role="tab" aria-selected={on} aria-controls={"ppanel-" + p.id} tabIndex={on ? 0 : -1} data-tab={p.id}
            onClick={() => onPick(p.id)} onKeyDown={(e: DfKeyEvent<HTMLButtonElement>) => onKey(e, i)}
            style={{ display: "flex", flexDirection: "column", gap: 4, textAlign: "left", padding: "6px 8px", borderRadius: 8, cursor: "pointer", fontFamily: theme.font.family, color: theme.text.primary,
              background: on ? theme.fill.secondary : theme.bg.base, border: "2px solid " + (on ? theme.text.primary : theme.border.default) }}>
            <span style={{ fontSize: 11, fontWeight: 600 }}>{(i + 1) + " · " + p.icon + " " + p.name}</span>
            <span style={{ fontSize: 13, fontWeight: 700, fontVariantNumeric: "tabular-nums" }}>{p.chip}</span>
            <span style={{ fontSize: 10.5, color: theme.text.secondary }}>{p.mark + " " + p.markName}</span>
          </button>
        );
      })}
    </div>
  );
}


function ProblemCard({ p }: { p: Prob }) {
  const theme = dfUseTheme();
  const rows: { k: string; v: string }[] = [
    { k: "Why it matters", v: p.why }, { k: "The fix", v: p.fix }, { k: "Where it lands", v: p.lands }, { k: "Status", v: p.mark + " " + p.markName },
  ];
  return (
    <div data-card={p.id} style={{ border: "2px solid " + theme.border.default, borderRadius: 10, padding: "10px 12px", display: "flex", flexDirection: "column", gap: 6, fontFamily: theme.font.family, color: theme.text.primary }}>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 16, alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ flex: "1 1 320px", fontSize: 17, lineHeight: 1.3, fontWeight: 700 }}>{p.icon + " " + p.statement}</div>
        <div style={{ flex: "0 0 auto", border: "1px solid " + theme.border.default, borderRadius: 8, padding: "3px 10px", textAlign: "center" }}>
          <div style={{ fontSize: 10, color: theme.text.secondary }}>Key number</div>
          <div style={{ fontSize: 15, fontWeight: 700, fontVariantNumeric: "tabular-nums" }}>{p.chip}</div>
        </div>
      </div>
      {rows.map((r: { k: string; v: string }) => (
        <div key={r.k} style={{ display: "flex", flexWrap: "wrap", gap: "1px 12px", fontSize: 13, lineHeight: 1.4 }}>
          <div style={{ flex: "0 0 92px", fontWeight: 600, color: theme.text.secondary }}>{r.k}</div>
          <div style={{ flex: "1 1 420px", minWidth: 0 }}>{r.v}</div>
        </div>
      ))}
    </div>
  );
}

// ---- kit: mind-map tree with Expand all / Collapse all / Reset (build `root` with TNode literals or mdLeaf) ----
function MindMap({ root, legend, label }: { root: TNode; legend?: string; label?: string }) {
  const theme = dfUseTheme();
  const [mode, setMode] = dfUseState<number>(0);
  const sb: DfCSS = { border: "1px solid " + theme.border.default, background: theme.bg.base, color: theme.text.primary, borderRadius: 6, padding: "1px 8px", fontSize: 11, cursor: "pointer" };
  return (
    <div data-mindmap="1" style={{ display: "flex", flexDirection: "column", gap: 4, fontFamily: theme.font.family, color: theme.text.primary }}>
      <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: 8, fontSize: 11, color: theme.text.secondary }}>
        <span>{legend || "✅ done · ⚠️ estimate or proposal · 🔍 unknown · ❌ missing · sources at the end of each line"}</span>
        <button type="button" style={sb} onClick={() => setMode(1)}>Expand all</button>
        <button type="button" style={sb} onClick={() => setMode(2)}>Collapse all</button>
        <button type="button" style={sb} onClick={() => setMode(0)}>Reset</button>
      </div>
      <div role="tree" aria-label={label || "Mind map"}><TreeRow key={mode} n={root} depth={0} mode={mode} /></div>
    </div>
  );
}

// ---- kit: inline text (**bold**, `code`, [link](url)) ----
function PaperInline({ s }: { s: string }) {
  const theme = useGrokTheme();
  const termKeys = Object.keys(KIT_TERMS).sort((a: string, b: string) => b.length - a.length);
  const termRe = new RegExp("\\b(" + termKeys.map((k: string) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")\\b", "g");
  const plain = (t: string, key: string) => (
    <span key={key}>
      {t.split(termRe).map((seg: string, i: number) =>
        KIT_TERMS[seg] !== undefined ? (
          <span key={i} title={KIT_TERMS[seg]} style={{ borderBottom: "1px dotted " + theme.text.tertiary, cursor: "help" }}>{seg}</span>
        ) : (
          <span key={i}>{seg}</span>
        )
      )}
    </span>
  );
  const parts = s.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))/g);
  return (
    <span>
      {parts.map((p: string, i: number) => {
        if (p.startsWith("**") && p.endsWith("**") && p.length > 4) return <strong key={i}>{plain(p.slice(2, -2), "b" + i)}</strong>;
        if (p.startsWith("`") && p.endsWith("`") && p.length > 2)
          return <code key={i} style={{ fontFamily: theme.font.mono, fontSize: "0.9em", background: theme.fill.secondary, padding: "0 4px", borderRadius: 4, overflowWrap: "anywhere" }}>{p.slice(1, -1)}</code>;
        const m = /^\[([^\]]+)\]\(([^)]+)\)$/.exec(p);
        if (m) {
          return /^https?:/.test(m[2]) ? <a key={i} href={m[2]} target="_blank" rel="noreferrer" style={{ color: theme.text.accent }}>{m[1]}</a> : <span key={i}>{m[1]}</span>;
        }
        return plain(p, "t" + i);
      })}
    </span>
  );
}

function Fig({ n, cap, children, w }: { n: number; cap: string; children?: DfReact; w?: number }) {
  const theme = dfUseTheme();
  return (
    <figure data-fig={n} style={{ margin: 0, minWidth: 0, flex: w ? "0 0 " + w + "px" : "1 1 280px", maxWidth: "100%", display: "flex", flexDirection: "column", gap: 3, fontFamily: theme.font.family }}>
      {children}
      <figcaption style={{ fontSize: 11, lineHeight: 1.35, color: theme.text.secondary }}><strong style={{ color: theme.text.primary }}>{"Figure " + n + ". "}</strong>{cap}</figcaption>
    </figure>
  );
}

function FigRow({ children }: { children?: DfReact }) {
  return <div style={{ display: "flex", flexWrap: "wrap", gap: 14, alignItems: "flex-start", margin: "4px 0" }}>{children}</div>;
}

type MiniSeries = { name: string; color: string; values: number[] };

type MiniSpec = { cats: string[]; series: MiniSeries[]; horizontal: boolean; stacked: boolean; unit: string; max: number; height: number };

function MiniBase({ spec, setHov }: { spec: MiniSpec; setHov: (s: string) => void }) {
  const theme = dfUseTheme();
  const W = 300, H = spec.height, padL = spec.horizontal ? 6 : 30, padR = 8, top = 10, bot = spec.horizontal ? 8 : 18;
  const pw = W - padL - padR, ph = H - top - bot;
  const nC = spec.cats.length, nS = spec.series.length;
  const parts: DfReact[] = [];
  if (spec.horizontal) {
    const rh = ph / nC;
    spec.cats.forEach((c: string, ci: number) => {
      let x = padL;
      spec.series.forEach((s: MiniSeries, si: number) => {
        const v = s.values[ci], w = (v / spec.max) * pw, y = top + ci * rh + rh * 0.15;
        parts.push(<rect key={"r" + ci + "-" + si} x={x} y={y} width={w} height={rh * 0.7} fill={s.color} tabIndex={0} data-bar="1" onMouseEnter={() => setHov(s.name + " · " + c + ": " + v + spec.unit)} onMouseLeave={() => setHov("")} onFocus={() => setHov(s.name + " · " + c + ": " + v + spec.unit)} onBlur={() => setHov("")} style={{ cursor: "pointer" }}><title>{s.name + " · " + c + ": " + v + spec.unit}</title></rect>);
        x += w;
      });
    });
  } else {
    const gw = pw / nC, bw = (gw * 0.7) / nS;
    spec.cats.forEach((c: string, ci: number) => {
      spec.series.forEach((s: MiniSeries, si: number) => {
        const v = s.values[ci], h = (v / spec.max) * ph, x = padL + ci * gw + gw * 0.15 + si * bw;
        parts.push(<rect key={"r" + ci + "-" + si} x={x} y={top + ph - h} width={bw - 2} height={h} fill={s.color} tabIndex={0} data-bar="1" onMouseEnter={() => setHov(s.name + " · " + c + ": " + v + spec.unit)} onMouseLeave={() => setHov("")} onFocus={() => setHov(s.name + " · " + c + ": " + v + spec.unit)} onBlur={() => setHov("")} style={{ cursor: "pointer" }}><title>{s.name + " · " + c + ": " + v + spec.unit}</title></rect>);
        parts.push(<text key={"t" + ci + "-" + si} x={x + bw / 2 - 1} y={top + ph - h - 3} fontSize={10} textAnchor="middle" fill={MS_INK}>{String(v)}</text>);
      });
      parts.push(<text key={"c" + ci} x={padL + ci * gw + gw / 2} y={top + ph + 12} fontSize={10} textAnchor="middle" fill={MS_INK}>{c}</text>);
    });
  }
  return (
    <svg width="100%" viewBox={"0 0 " + W + " " + H} role="img" aria-label={spec.cats.join(", ") + ": " + spec.series.map((x: MiniSeries) => x.name + " " + x.values.join("/")).join("; ")}>
      {parts}

    </svg>
  );
}

function MiniChart({ spec, label }: { spec: MiniSpec; label: string }) {
  const theme = dfUseTheme();
  const [hov, setHov] = dfUseState<string>("");
  return (
    <div role="group" aria-label={label} data-minichart="1" style={{ position: "relative", width: "100%", fontFamily: theme.font.family }}>
      <MiniBase spec={spec} setHov={setHov} />
      <div style={{ display: "flex", flexWrap: "wrap", gap: "2px 10px", fontSize: 11, color: theme.text.secondary, marginTop: 2 }}>
        {spec.series.map((s: MiniSeries) => (<span key={s.name} style={{ display: "inline-flex", alignItems: "center", gap: 4 }}><span style={{ width: 8, height: 8, background: s.color, display: "inline-block" }} />{spec.horizontal ? s.name + " " + s.values[0] + spec.unit : s.name}</span>))}
      </div>
      <div data-tip="1" aria-live="polite" style={{ position: "absolute", top: 0, right: 0, fontSize: 11, lineHeight: 1.3, padding: "2px 6px", borderRadius: 6, background: theme.bg.elevated, border: "1px solid " + theme.border.default, color: theme.text.primary, opacity: hov ? 1 : 0, pointerEvents: "none" }}>{hov ? hov : "hover a bar"}</div>
    </div>
  );
}

type Shot = { src: string; alt: string; ratio: string; n: number; cap: string };

function Lightbox({ shots, idx, onGo, onClose }: { shots: Shot[]; idx: number; onGo: (i: number) => void; onClose: () => void }) {
  const s = shots[idx];
  const closeRef = dfUseRef<HTMLButtonElement | null>(null);
  dfUseEffect(() => {
    if (closeRef.current) closeRef.current.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      else if (e.key === "ArrowRight" && idx < shots.length - 1) onGo(idx + 1);
      else if (e.key === "ArrowLeft" && idx > 0) onGo(idx - 1);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [idx, shots.length]);
  const b: DfCSS = { background: "#fff", color: "#111", border: 0, borderRadius: 6, padding: "4px 12px", fontSize: 14, cursor: "pointer" };
  return (
    <div role="dialog" aria-modal="true" aria-label={s.n ? "Figure " + s.n + " enlarged" : "Image enlarged"} data-lightbox="1" onClick={onClose}
      style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, zIndex: 1000, background: "rgba(0,0,0,0.85)", display: "flex", alignItems: "center", justifyContent: "center", padding: 16, overflow: "auto" }}>
      <div onClick={(e: DfMouseEvent) => e.stopPropagation()} style={{ width: "min(1100px, 94vw)", display: "flex", flexDirection: "column", gap: 8 }}>
        <Image src={s.src} alt={s.alt} ratio={s.ratio} />
        <div style={{ color: "#fff", fontSize: 13, lineHeight: 1.4 }}>{s.n ? "Figure " + s.n + ". " : ""}{s.cap}</div>
        <div style={{ display: "flex", gap: 8 }}>
          <button type="button" style={b} disabled={idx === 0} onClick={() => onGo(idx - 1)} aria-label="Previous figure">‹ Prev</button>
          <button type="button" style={b} disabled={idx >= shots.length - 1} onClick={() => onGo(idx + 1)} aria-label="Next figure">Next ›</button>
          <button type="button" ref={closeRef} style={b} onClick={onClose} aria-label="Close">Close ✕</button>
        </div>
      </div>
    </div>
  );
}

function ShotCarousel({ shots }: { shots: Shot[] }) {
  const theme = dfUseTheme();
  const rail = dfUseRef<HTMLDivElement | null>(null);
  const [open, setOpen] = dfUseState<number>(-1);
  const go = (d: number) => { const el = rail.current; if (el) el.scrollBy({ left: d * 240, behavior: "smooth" }); };
  const arrow: DfCSS = { flex: "0 0 auto", width: 24, height: 24, borderRadius: 12, border: "1px solid " + theme.border.default, background: theme.bg.base, color: theme.text.primary, cursor: "pointer", fontSize: 14, lineHeight: 1 };
  return (
    <div data-carousel="1" style={{ flex: "1 1 330px", minWidth: 0, display: "flex", alignItems: "flex-start", gap: 6, fontFamily: theme.font.family }}>
      {shots.length > 1 ? <button type="button" aria-label="Previous figure" style={arrow} onClick={() => go(-1)}>{"‹"}</button> : null}
      <div ref={rail} style={{ display: "flex", gap: 10, overflowX: "auto", scrollSnapType: "x mandatory", flex: 1, minWidth: 0, paddingBottom: 2 }}>
        {shots.map((s: Shot, i: number) => (
          <figure key={s.src} data-fig={s.n} style={{ margin: 0, flex: "0 0 230px", scrollSnapAlign: "start", display: "flex", flexDirection: "column", gap: 3 }}>
            <button type="button" data-thumb={s.n} aria-label={"Enlarge figure " + s.n} onClick={() => setOpen(i)} style={{ padding: 0, border: "1px solid " + theme.border.default, borderRadius: 6, overflow: "hidden", cursor: "zoom-in", background: "transparent", display: "block" }}>
              <Image src={s.src} alt={s.alt} ratio={s.ratio} />
            </button>
            <figcaption style={{ fontSize: 11, lineHeight: 1.35, color: theme.text.secondary }}><strong style={{ color: theme.text.primary }}>{"Figure " + s.n + ". "}</strong>{s.cap}</figcaption>
          </figure>
        ))}
      </div>
      {shots.length > 1 ? <button type="button" aria-label="Next figure" style={arrow} onClick={() => go(1)}>{"›"}</button> : null}
      {open >= 0 ? <Lightbox shots={shots} idx={open} onGo={setOpen} onClose={() => setOpen(-1)} /> : null}
    </div>
  );
}

function ZoomImage({ src, alt, ratio }: { src: string; alt: string; ratio?: string; width?: string | number; caption?: string }) {
  const theme = dfUseTheme();
  const [open, setOpen] = dfUseState<boolean>(false);
  const shot: Shot = { n: 0, src, alt, ratio: ratio ? ratio : "16/9", cap: alt };
  return (
    <div data-zoom="1" style={{ width: 260, maxWidth: "100%" }}>
      <button type="button" aria-label={"Enlarge image: " + alt.slice(0, 60)} onClick={() => setOpen(true)} style={{ padding: 0, border: "1px solid " + theme.border.default, borderRadius: 6, overflow: "hidden", cursor: "zoom-in", background: "transparent", display: "block", width: "100%" }}>
        <Image src={src} alt={alt} ratio={ratio} />
      </button>
      {open ? <Lightbox shots={[shot]} idx={0} onGo={() => undefined} onClose={() => setOpen(false)} /> : null}
    </div>
  );
}

type TNode = { mark: string; text: string; src: string; kids: TNode[]; extra?: DfReact };

function TreeRow({ n, depth, mode }: { n: TNode; depth: number; mode: number }) {
  const theme = dfUseTheme();
  const has = n.kids.length > 0 || n.extra !== undefined;
  const [open, setOpen] = dfUseState<boolean>(mode === 1 ? true : mode === 2 ? false : depth < 1);
  return (
    <div role="treeitem" aria-expanded={has ? open : undefined} aria-selected={false} data-depth={depth}>
      <div style={{ display: "flex", gap: 5, alignItems: "baseline", fontSize: 13, lineHeight: 1.4, padding: "1px 0" }}>
        {has ? (
          <button type="button" aria-label={(open ? "Collapse " : "Expand ") + n.text.replace(/[*`]/g, "").slice(0, 50)} onClick={() => setOpen(!open)}
            style={{ flex: "0 0 16px", width: 16, border: 0, background: "transparent", cursor: "pointer", color: theme.text.secondary, padding: 0, fontSize: 12 }}>{open ? "▾" : "▸"}</button>
        ) : <span style={{ flex: "0 0 16px", width: 16, textAlign: "center", color: theme.text.tertiary }}>{"·"}</span>}
        {n.mark ? <span style={{ flex: "0 0 auto" }}>{n.mark}</span> : null}
        <span style={{ flex: 1, minWidth: 0, fontWeight: depth <= 0 ? 600 : 400 }}>
          <PaperInline s={n.text} />
          {n.src ? <span style={{ marginLeft: 6, fontSize: 11, fontWeight: 400, color: theme.text.tertiary }}><PaperInline s={n.src} /></span> : null}
        </span>
      </div>
      {open && has ? (
        <div role="group" style={{ marginLeft: 7, paddingLeft: 10, borderLeft: "1px solid " + theme.border.default }}>
          {n.extra !== undefined ? <div style={{ margin: "4px 0" }}>{n.extra}</div> : null}
          {n.kids.map((k: TNode, i: number) => <TreeRow key={i} n={k} depth={depth + 1} mode={mode} />)}
        </div>
      ) : null}
    </div>
  );
}

function mdSplitSteps(t: string, dflt: string): TNode | null {
  const m = /^(.*?)\s1\.\s/.exec(t);
  if (!m || m[1].length > 80) return null;
  const at: number[] = [m[1].length];
  let n = 2, from = m[0].length;
  for (;;) {
    const tag = " " + n + ". ";
    let k = t.indexOf(tag, from);
    while (k >= 0 && !/[A-Z`]/.test(t.charAt(k + tag.length))) k = t.indexOf(tag, k + 1);
    if (k < 0) break;
    at.push(k); from = k + tag.length; n++;
  }
  if (n < 4) return null;
  const kids: TNode[] = at.map((st: number, i: number) => mdLeaf(t.slice(st, i + 1 < at.length ? at[i + 1] : t.length).trim().replace(/^(\d+)\.\s+/, "$1 · "), dflt));
  return { mark: "", text: m[1], src: "", kids };
}

function mdLeaf(raw: string, dflt: string): TNode {
  const t = raw.replace(/\n+/g, " ").trim();
  const steps = mdSplitSteps(t, dflt);
  if (steps) return steps;
  const re = /(✅|⚠️|🔍|❌)/g;
  let last = -1, lastStr = "", m: RegExpExecArray | null;
  while ((m = re.exec(t)) !== null) { last = m.index; lastStr = m[0]; }
  if (last > 20) {
    const tail = t.slice(last + lastStr.length).trim();
    if (tail.indexOf("`") >= 0 && tail.length < 110) return { mark: lastStr, text: t.slice(0, last).trim(), src: tail, kids: [] };
  }
  const first = /(✅|⚠️|🔍|❌)/.exec(t);
  if (first) return { mark: first[1], text: t.replace(first[1], "").replace(/\s{2,}/g, " ").trim(), src: "", kids: [] };
  return { mark: dflt, text: t, src: "", kids: [] };
}

function NestTree({ nodes, label }: { nodes: TNode[]; label: string }) {
  return <div role="tree" aria-label={label}>{nodes.map((n: TNode, i: number) => <TreeRow key={i} n={n} depth={1} mode={0} />)}</div>;
}

function rankNode(r: string[]): TNode {
  const mk = /(✅|⚠️|🔍|❌)/.exec(r[4] || "");
  const first = (x: string) => x.split(/(?<=[.)])\s/)[0];
  const cell = (k: string, v: string): TNode => ({ mark: "", text: "**" + k + ":** " + v, src: "", kids: [] });
  return { mark: mk ? mk[1] : "⚪", text: "**" + r[0] + "** — " + first(r[1]) + " · " + first(r[4].replace(/^(✅|⚠️|🔍|❌)\s*/, "")), src: "",
    kids: [cell("Gain on the test set", r[1]), cell("Cost and latency", r[2]), cell("Effort and needs", r[3]), cell("Status and why this rank", r[4])] };
}

function RankList({ rows, note, foot }: { rows: string[][]; note?: string; foot?: DfReact }) {
  const nodes = dfUseMemo((): TNode[] => {
    const top = rows.filter((r: string[]) => /^[123] ·/.test(r[0])), rest = rows.filter((r: string[]) => !/^[123] ·/.test(r[0]));
    return top.concat(rest).map(rankNode);
  }, [rows]);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
      <NestTree nodes={nodes.slice(0, 3)} label="Top 3 ranked methods" />
      <Section heading={"The other " + (rows.length - 3) + " methods and how rank is set (expand)"} collapsible defaultOpen={false}>
        <NestTree nodes={nodes.slice(3)} label="Other ranked methods" />
        {note ? <Text>{note}</Text> : null}
        {foot}
      </Section>
    </div>
  );
}

function NestList({ groups }: { groups: [string, string[]][] }) {
  const nodes = dfUseMemo((): TNode[] => groups.map((g: [string, string[]]): TNode => ({
    mark: "", text: "**" + g[0] + "**", src: "",
    kids: g[1].map((h: string): TNode => { const m = /(✅|⚠️|🔍|❌|🗑️)/.exec(h); return { mark: m ? m[1] : "⚪", text: h.replace(/(✅|⚠️|🔍|❌|🗑️)\s*/, ""), src: "", kids: [] }; }),
  })), [groups]);
  return <div role="tree" aria-label="Code changes">{nodes.map((n: TNode, i: number) => <TreeRow key={i} n={n} depth={0} mode={0} />)}</div>;
}

function MetricTree({ rows, groups: mtGroups, title }: { rows: string[][]; groups?: string[][]; title?: string }) {
  const root = dfUseMemo((): TNode => {
    const groups: TNode[] = [];
    rows.forEach((r: string[]) => {
      const hit = (mtGroups || []).filter((g: string[]) => r[0].indexOf(g[0]) === 0)[0];
      const gname = hit ? hit[1] : "Other";
      let g = groups.filter((x: TNode) => x.text === "**" + gname + "**")[0];
      if (!g) { g = { mark: "", text: "**" + gname + "**", src: "", kids: [] }; groups.push(g); }
      const lab = r[4] || "";
      const mk = /(✅|⚠️|🔍|❌)/.exec(lab);
      g.kids.push({ mark: mk ? mk[1] : "⚪", text: "**" + r[0].replace(/^\S+\s/, "") + ":** " + r[1] + " → " + r[2] + " · " + r[3], src: lab.replace(/(✅|⚠️|🔍|❌)\s*/, ""), kids: [] });
    });
    groups.forEach((g: TNode) => { g.mark = g.kids.every((k: TNode) => k.mark === "✅") ? "✅" : "⚠️"; });
    return { mark: "", text: "**" + (title || "Metrics: today → after") + "** (line = metric: today → after · change; source at the end)", src: "", kids: groups };
  }, [rows, mtGroups, title]);
  return <div role="tree" aria-label="Metrics, today and after" data-metric-tree="1"><TreeRow n={root} depth={0} mode={1} /></div>;
}

// ---- kit: chart spec helpers. All three render through <MiniChart spec={...} label="..." /> (hover or focus shows the value) ----
// Grouped or single bar: groupedBar(["4k","8k"], [{ name: "Today", color: MS_SLATE, values: [20,30] }, { name: "After", color: MS_GREEN, values: [35,50] }], 260, " queries")
function groupedBar(cats: string[], series: MiniSeries[], max: number, unit: string, height?: number): MiniSpec {
  return { cats, series, horizontal: false, stacked: false, unit, max, height: height || 200 };
}
// Share bar: one thin stacked bar that adds to `total`. shareBar([{ name: "Failed", color: MS_RED, values: [30] }, { name: "Ok", color: MS_SLATE, values: [70] }], 100, " calls")
function shareBar(series: MiniSeries[], total: number, unit: string): MiniSpec {
  return { cats: [""], series, horizontal: true, stacked: true, unit, max: total, height: 56 };
}

// ---- PAGE BODY: replace the sample data below. Keep the structure (sentence, tabs, panel, mind map, folds). ----
// SYNTHETIC EXAMPLE: the library catalogue, the tools and every number here are invented for this template.
const PROBS_DEMO: Prob[] = [
  { id: "a", icon: "🧭", name: "Right record missing", chip: "30 of 100 (30%)", statement: "The right catalogue record reaches the answer for only 30 of 100 searches (30%).",
    why: "A missing record is a silent miss.", fix: "Show each hit with its neighbours: 50 of 100 (+67%).", lands: "PR 12 (⚠️ proposed).", mark: "⚠️", markName: "proposed" },
  { id: "b", icon: "⏱️", name: "Tool is slow", chip: "90 s of 300 s (30%)", statement: "One lookup tool takes 90 s of a 300 s run (30%).",
    why: "It is the biggest single time loss.", fix: "Cut 7 lookups to 2.", lands: "PR 15 (✅ on main).", mark: "✅", markName: "on main" },
];
const SPEC_GROUP: MiniSpec = groupedBar(["small", "medium", "large"], [{ name: "Today", color: MS_SLATE, values: [20, 30, 45] }, { name: "After", color: MS_GREEN, values: [35, 50, 60] }], 100, " of 100 searches");
const SPEC_SHARE: MiniSpec = shareBar([{ name: "lookup", color: MS_BLUE, values: [90] }, { name: "fetch", color: MS_AMBER, values: [120] }, { name: "model", color: MS_TEAL, values: [90] }], 300, " s");
const SHOTS_DEMO: Shot[] = [
  { n: 2, src: "asset:sample-a.svg", alt: "Sample page A. A red box marks the key line.", ratio: "1200/700", cap: "The key line sits low on the page." },
  { n: 3, src: "asset:sample-b.svg", alt: "Sample page B. A red box marks the key line.", ratio: "1200/700", cap: "The same line on page B." },
  { n: 4, src: "asset:sample-c.svg", alt: "Sample page C. A red box marks the key line.", ratio: "1200/700", cap: "And on page C." },
];
const MAP_DEMO: TNode = { mark: "⚠️", text: "**Catalogue search: requirement doc**, 2 sections", src: "", kids: [
  { mark: "⚠️", text: "**1 · Problem** — plain one-line answer", src: "", kids: [
    mdLeaf("The right record reaches the answer on 30% of searches. ✅ `test run, invented`", "⚠️"),
    mdLeaf("**Steps today** 1. A worker searches. 2. It fetches the top records. 3. It saves an answer. 4. A librarian reviews.", "⚠️") ] },
  { mark: "🔍", text: "**2 · Open questions** — what is unknown", src: "", kids: [mdLeaf("Which collections fail? 🔍 not grouped yet", "🔍")] },
] };
const METRIC_ROWS: string[][] = [
  ["🧭 Right record in view, medium", "30/100 (30%)", "50/100 (50%)", "+20 searches · +67%", "✅ test run, invented"],
  ["⚡ Selection time, p95", "12.0 ms", "12.5 ms", "+0.5 ms", "✅ test run, invented"],
];
const METRIC_GROUPS: string[][] = [["🧭", "🧭 Right record in view"], ["⚡", "⚡ Speed"]];

export default function App() {
  const theme = useGrokTheme();
  const [tab, setTab] = useState<string>("a");
  const cur: Prob = PROBS_DEMO.filter((p: Prob) => p.id === tab)[0];
  return (
    <Page title="Template: paper-style Page (synthetic example)" summary="Start every new Page from this file. All numbers here are invented." width="column">
      <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        <div style={{ fontSize: 19, lineHeight: 1.3, fontWeight: 700, color: theme.text.primary }}>One plain sentence says what is wrong and how big it is.</div>
        <div style={{ fontSize: 11.5, color: theme.text.secondary }}>Legend: ✅ measured · ⚠️ estimate or proposal · 🔍 not measured · ❌ failed · 💲 cost · ⚡ speed</div>
      </div>
      <ProblemTabs probs={PROBS_DEMO} active={tab} onPick={(id: string) => setTab(id)} label="Problems, one tab each" />
      <div role="tabpanel" id={"ppanel-" + tab} aria-labelledby={"ptab-" + tab} tabIndex={0} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        <ProblemCard p={cur} />
        {tab === "a" ? (<>
          <FigRow>
            <Fig n={1} w={300} cap="Plain ranking shows the right record for 30 of 100 searches at medium. The fix shows it for 50 (+67%)."><MiniChart spec={SPEC_GROUP} label="Today versus after at three sizes" /></Fig>
            <ShotCarousel shots={SHOTS_DEMO} />
          </FigRow>
          <MetricTree rows={METRIC_ROWS} groups={METRIC_GROUPS} />
        </>) : (<>
          <FigRow>
            <Fig n={5} w={300} cap="One lookup tool takes 90 s of the 300 s run (30%)."><MiniChart spec={SPEC_SHARE} label="Time share of one run" /></Fig>
          </FigRow>
        </>)}
        <Section heading="Details: error, step, root cause, fix steps (expand)" collapsible defaultOpen={false}>
          <Text>Long text, tables and code go in a fold like this one.</Text>
        </Section>
      </div>
      <MindMap root={MAP_DEMO} label="Requirement doc as a mind map" />
      <Section heading="Ranked methods (expand)" collapsible defaultOpen={false}>
        <RankList rows={[["1 · Do A", "✅ +67%", "💲 $0", "Effort M", "⚠️ proposed"], ["2 · Do B", "✅ +10%", "💲 $0", "Effort S", "✅ on main"], ["3 · Do C", "🔍 unknown", "💲 $1", "Effort L", "🔍 not run"], ["4 · Do D", "⚠️ small", "💲 $2", "Effort L", "⚠️ proposed"]]} />
      </Section>
      <Section heading="Code changes (expand)" collapsible defaultOpen={false}>
        <NestList groups={[["On main", ["✅ PR 15 · one lock per record"]], ["Proposed", ["⚠️ PR 12 · expand each hit to its neighbours"]]]} />
      </Section>
    </Page>
  );
}
