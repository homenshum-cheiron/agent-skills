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
