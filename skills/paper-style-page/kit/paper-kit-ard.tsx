// ---- kit (optional): ARD mind map built from the generated PT_STRIP / PT_ANS / PT_BODY data (agent-requirement-doc skill) ----
// Needs the generated types PtStrip, PtBlock, PtBody and the helper PtBlocks (all part of the generated top), plus MindMap, TNode, mdLeaf from this kit.
// Usage: <ArdMap title="Catalogue search: requirement doc (ARD)" />  and, below it, a folded <PtBlocks blocks={PT_AGENT} /> under "Agent context".
function ardBranch(s: PtStrip): TNode {
  const body = PT_BODY[s.n];
  const kids: TNode[] = [];
  kids.push({ mark: s.mark, text: "**Status:** " + s.why, src: "", kids: [] });
  if (body && body.lead) kids.push(mdLeaf(body.lead, s.mark));
  let base: TNode[] = kids;
  if (body) body.blocks.forEach((b: PtBlock) => {
    if (b.k === "h") { const g: TNode = { mark: "", text: "**" + b.x.replace(/^#+\s*/, "") + "**", src: "", kids: [] }; kids.push(g); base = g.kids; }
    else if (b.k === "p") base.push(mdLeaf(b.x, s.mark));
    else if (b.k === "ul") {
      let st: TNode[][] = [base];
      b.it.forEach((it: { d: number; x: string }) => {
        const node = mdLeaf(it.x, s.mark);
        const d = Math.min(it.d, st.length - 1);
        st[d].push(node);
        st = st.slice(0, d + 1).concat([node.kids]);
      });
    } else if (b.k === "tbl") {
      const g: TNode = { mark: "", text: "Table: " + b.c.join(" · "), src: "", kids: b.r.map((r: string[]) => mdLeaf(r.join(" · "), s.mark)) };
      base.push(g);
    }
  });
  if (body && body.agent.length > 0) kids.push({ mark: "🤖", text: "Agent context (paths, hashes, raw numbers)", src: "", kids: [], extra: <PtBlocks blocks={body.agent} /> });
  const ans = PT_ANS[s.n] ? " — " + PT_ANS[s.n] : "";
  return { mark: s.mark, text: "**" + s.n + " · " + s.short + "**" + ans, src: "", kids };
}
function ArdMap({ title }: { title: string }) {
  const root = dfUseMemo((): TNode => ({ mark: "⚠️", text: title + ", " + PT_STRIP.length + " sections", src: "", kids: PT_STRIP.map((s: PtStrip) => ardBranch(s)) }), [title]);
  return <MindMap root={root} label={title} legend="✅ done · ⚠️ estimate or proposal · 🔍 unknown · ❌ missing · sources at the end of each line" />;
}
