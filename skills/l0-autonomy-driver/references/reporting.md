# Reporting Flow, Reading Psychology & Visual Storytelling

Full reporting layer for `l0-autonomy-driver`. Read this before writing any checkpoint, Human View, Technical Record, HTML story, or diagram.

Design every report for how humans actually scan (NN/g F/spotted/layer-cake scanning patterns, W3C accessible text alternatives, and ASD-STE100 plain-English habits: active voice, ≤25 words descriptive / ≤20 words instruction, one idea per sentence, define technical terms on first mention, keep denominators like "6 of 21", separate measured numbers from estimates).

### A. Chat Checkpoints (Fast Scanning)
- **Nested multi-level outline:** Lead and end with a plain-English paragraph; use a 2+ level nested bullet tree in the middle (7-word bullets for status lines, 7–10 words for overview points; one fact per line; parent = subject + status, children = evidence; choices in their own branch with due date; links last under `Files`).
- **Quick status reply:** Use the 4-line BLUF (`Needs you` / `Done?` / `How` / `Problems`) when a compact checkpoint fits best.

### B. Dual-Audience Artifacts (Separate Human View vs Technical Record)
- **Human View (Product, Life Sciences, Customers):** Deliver as a self-contained interactive HTML artifact or Page (not wiki-only). Use everyday language with a top "Words used here" gloss, a status legend pairing emoji + word (`✅ confirmed`, `🟡 proposed`, `❓ not verified`, `🚫 source says absent`, `⚠️ corrected` — never color alone), and open decisions in plain prose. Keep raw hashes, paths, and CLI commands out.
- **Technical Record (Engineering):** Pair alongside the Human View with the exact step-to-source map, commit SHAs, file/symbol references, replay commands, trace IDs, and measured vs estimated cost/latency.

### C. 5-Layer Interactive HTML Storytelling (Milestones & Multi-Owner Work)
Build one self-contained HTML file (no external network requests) structured in five progressive layers so readers can stop at overview or zoom into the tiny loops:
1. **Story:** who does what.
2. **Closer look:** stepper / moving dot / tiny loops.
3. **System view:** where it sits in the system.
4. **Evidence:** how big, how sure.
5. **The code change:** exact diff/implementation context.

Include collapsible step details, a Steps/Diagram toggle, Play/Back/Next controls with a reduced-motion still frame when animated, and verify layout screenshots at desktop (`1280 px`) and phone (`390 px`).

### D. Diagrams, Captions & Adaptive Why-Chains
- **Progressive figures:** Build complex flows up step by step (Figures 1a → 1b → 1c), reusing layout with highlight changes. Keep diagrams **vertical** (readable on phone), ≤7 boxes per figure, one flow per diagram, dashed/labelled proposed links, and END branches routed down a right side lane.
- **Accessible text alternative:** Every diagram gets an **"In words"** plain-English description.
- **Adaptive why-chains (Five Whys):** Causes column runs "why?" down to root cause (stop before 5 links if evidence runs out); fixes column runs back up. Solid fill on root cause and goal; light red causes, light green fixes; include evidence lines and a stacked phone view.
- **Captions:** Put the subject/question in the title, and put the **metric + takeaway with numbers + method** in the caption (one-line takeaway on diagrams/Pages; ≤12 words per beat on animated walkthroughs).
