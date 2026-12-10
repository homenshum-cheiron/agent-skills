// Open stand-in for the "grok/canvas" module, used only by the local headless layout checker.
//
// The kit's Page sources import Page, Section, Text, Image and React hooks from "grok/canvas", the
// Grok Bot canvas runtime. That runtime is not part of this repository. This file rebuilds the few
// pieces the kit uses (Page, Section, Text, Image and the hooks) from plain React, with the spacing
// measured on a live canvas render: body padding 24px 32px, a 700 px column, 32 px between top-level
// blocks, 54 px above a section and 64 px above a section that follows a top-level block.
// It is an approximation for layout checks (height, figure size, text length, captions, console errors).
// It is not the live renderer, so small pixel differences are expected.
import * as React from "react";
import { createRoot } from "react-dom/client";

export const useState = React.useState;
export const useEffect = React.useEffect;
export const useMemo = React.useMemo;
export const useRef = React.useRef;
export const useCallback = React.useCallback;
export const Fragment = React.Fragment;

const FONT = '-apple-system, BlinkMacSystemFont, system-ui, "Segoe UI", sans-serif';
const THEME = {
  bg: { base: "rgb(252, 252, 252)", elevated: "rgb(252, 252, 252)" },
  border: { default: "rgba(20, 20, 20, 0.15)" },
  fill: { secondary: "rgba(119, 119, 119, 0.09)" },
  font: { family: FONT, mono: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" },
  text: { primary: "rgb(20, 20, 20)", secondary: "rgba(20, 20, 20, 0.6)", tertiary: "rgba(20, 20, 20, 0.4)", accent: "rgb(12, 100, 193)" },
};
export function useGrokTheme() { return THEME; }

const h = React.createElement;
const WIDTHS = { column: 700, wide: 1080, full: 1280 };

export function Page({ title, summary, width, children }) {
  // The canvas runtime gives every top-level block a 32 px gap above it, and 64 px above a section.
  const items = React.Children.toArray(children).map((child) => {
    if (!React.isValidElement(child)) return child;
    const margin = child.type === Section ? 64 : 32;
    return h("div", { "data-slot": margin, style: { marginTop: margin } }, child);
  });
  return h("div", {
    "data-page-width": width || "column",
    style: { maxWidth: WIDTHS[width] || 700, margin: "0 auto", fontFamily: FONT, color: THEME.text.primary, overflowWrap: "anywhere" },
  },
    title ? h("h1", { style: { margin: 0, fontSize: 30, lineHeight: "36px", letterSpacing: "-0.4px", fontWeight: 600 } }, title) : null,
    summary ? h("p", { style: { margin: "20px 0 0", fontSize: 16, lineHeight: "24px", letterSpacing: "0.1px" } }, summary) : null,
    items);
}

export function Section({ heading, collapsible, defaultOpen, children }) {
  const [open, setOpen] = React.useState(collapsible ? defaultOpen !== false : true);
  const h2 = { margin: 0, fontSize: 24, lineHeight: "30px", letterSpacing: "-0.25px", fontWeight: 600, color: THEME.text.primary };
  return h("section", { style: { marginTop: 54 } },
    heading ? h("h2", { style: h2 },
      collapsible
        ? h("button", { type: "button", "aria-expanded": open, onClick: () => setOpen(!open),
            style: { padding: 0, margin: 0, display: "flex", alignItems: "flex-start", gap: 6, width: "100%", textAlign: "start", background: "none", border: "none", font: "inherit", color: "inherit", cursor: "pointer" } },
            h("span", { "aria-hidden": true, style: { display: "inline-block", width: 16, marginTop: 7, fontSize: 12, transform: open ? "none" : "rotate(-90deg)" } }, "▾"),
            h("span", null, heading))
        : heading) : null,
    open ? h("div", { style: { marginTop: 16 } }, children) : null);
}

export function Text({ children, ...rest }) {
  return h("p", { style: { margin: 0, fontSize: 16, lineHeight: "24px" }, ...rest }, children);
}

export function Image(p) {
  return h("img", { src: "/assets/" + String(p.src).replace("asset:", ""), alt: p.alt,
    style: { width: "100%", display: "block", aspectRatio: p.ratio ? String(p.ratio) : undefined } });
}

// Placeholders for other canvas blocks the template imports but does not render.
// If a Page renders one, it shows a labelled box so the checker still measures a size.
function placeholder(name) {
  return function Placeholder(props) {
    return h("div", { "data-canvas-placeholder": name, style: { border: "1px dashed rgba(20,20,20,0.3)", padding: 8 } },
      props && props.children ? props.children : "[" + name + " placeholder]");
  };
}
export const Callout = placeholder("Callout");
export const Table = placeholder("Table");
export const LinkCards = placeholder("LinkCards");
export const CodeBlock = placeholder("CodeBlock");
export const Properties = placeholder("Properties");
export const Rows = placeholder("Rows");
export const TableOfContents = placeholder("TableOfContents");

export function mount(App) {
  document.body.style.padding = "24px 32px";
  document.body.style.background = THEME.bg.base;
  const st = document.createElement("style");
  st.textContent = "[data-slot] > section { margin-top: 0 !important; }";
  document.head.appendChild(st);
  createRoot(document.getElementById("root")).render(h(App));
}
