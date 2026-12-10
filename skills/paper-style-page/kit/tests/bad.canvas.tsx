import { Page, Section, Text, Image, useGrokTheme } from "grok/canvas";
// Deliberately breaks every rule in check_page.py. Expected: FAIL on height, size, words, console, captions, svg-text.
export default function App() {
  const words = Array.from({ length: 90 }, (_, i) => "word" + i).join(" ");
  if (typeof window !== "undefined") setTimeout(() => { console.error("deliberate console error"); }, 300);
  return (
    <Page title="Bad page" summary="for check_page tests" width="column">
      <h1>Bad page</h1>
      <Image src="asset:sample-a.svg" alt="big uncaptioned image" ratio="1200/700" />
      <figure data-fig="1"><svg width="100%" height="60" viewBox="0 0 300 60" role="img" aria-label="chart"><text x="10" y="30" fill="#C21D2E" opacity="0.05">invisible text</text></svg></figure>
      <p>{words}</p>
      <div style={{ height: 8000 }}>tall</div>
    </Page>
  );
}
