import { ValidationStudy } from "./validation-study";
import { County } from "./county";
import { CaseStudy } from "./case-study";

const repository = "https://github.com/limingrui679-design/civicdecision-os";

const evidenceTypes = [
  ["Observed", "10 parsed public-data rows in the bounded reference sample."],
  ["Estimated", "3,239.695 people represented by an area-level need proxy."],
  ["Simulated", "Straight-line coverage around tract-centroid candidates."],
  ["Optimized", "55 bounded combinations evaluated against declared constraints."],
  ["Proposed", "Candidate points are demonstrations—not verified facilities."],
] as const;

const steps = [
  ["01", "Type the evidence", "Keep observed, estimated, simulated, optimized, and proposed claims separate."],
  ["02", "Run the decision", "Replay, simulate, and optimize within explicit data and method gates."],
  ["03", "Test reversals", "Show which assumptions can change the selected bounded option."],
  ["04", "Release or withhold", "Emit a DecisionPack—or preserve an auditable negative result."],
] as const;

export default function Home() {
  return (
    <main className="cd-home" id="top">
      <a className="cd-skip" href="#county">Skip to site comparison</a>
      {/* A streamed response can show the header before the study module arrives. */}
      <div id="study-pending" popover="auto">
        <span role="status">Opening study…</span>
        <a href="?study=worst-case">Reload study</a>
      </div>
      <header className="site-header">
        <a className="brand" href="#top" title="CivicDecision home">
          <span className="brand-mark" aria-hidden="true"><i /></span>
          <span><strong>CivicDecision</strong><small>Evidence OS</small></span>
        </a>
        <nav aria-label="Primary navigation">
          <a href="#county">Map</a>
          <a href="#comparison">Plans</a>
          <a href="#pilot">Pilot</a>
          <a href="#case">Walkthrough</a>
          <a href="#proof">Evidence</a>
          <a href="#start">Start</a>
        </nav>
        <div className="study-links"><button type="button" className="study-trigger" data-study-open="head" popoverTarget="study-pending" popoverTargetAction="show" aria-haspopup="dialog" aria-label="Open study · Which two sites hold up under pressure?"><svg viewBox="0 0 22 18" aria-hidden="true" width="19" height="18"><path d="M2 4h17M4 9h11M8 14h12" stroke="currentColor" strokeWidth="1.6"/><path d="M12 1v6M7 6v6M17 11v6" stroke="currentColor" strokeWidth="3"/></svg>Study</button><a className="header-link" data-repo="code" href="https://github.com/limingrui679-design/civicdecision-os/tree/main/web-demo" target="_blank" rel="noopener noreferrer">GitHub</a></div>
      </header>
      <div id="follow-up" />

      <County />
      <ValidationStudy />

      <section className="case-section" id="case" aria-labelledby="case-title">
        <div className="section case-shell">
          <div className="section-heading inverse">
            <div><p className="section-kicker">Separate heat-access study</p><h2 id="case-title">Suffolk heat access</h2></div>
            <p>Run the same ten-tract heat-access case under two different constraints. Compare a feasible plan with a zero-radius scenario where no plan qualifies.</p>
          </div>
          <CaseStudy />
          <div className="evidence-stack" role="group" aria-label="Evidence layers in the reference case">
            {evidenceTypes.map(([type, description]) => (
              <article key={type}><span>{type}</span><p>{description}</p></article>
            ))}
          </div>
          <p className="case-footnote">
            Tract centroids are not verified facilities; straight-line radius is not travel time; the population proxy is not individual demand. The selected bounded option is a methods result, not an implementation recommendation.
          </p>
        </div>
      </section>

      <section className="proof-band" id="proof" aria-label="Version 0.8.1 reference snapshot">
        <article><strong>258</strong><span>city records</span><small>highest available tier</small></article>
        <article><strong>240</strong><span>scenario designs</span><small>30 × 8 audited matrix</small></article>
        <article><strong>98</strong><span>DecisionPacks</span><small>including negative releases</small></article>
        <article><strong>800</strong><span>passing tests</span><small>v0.8.1 snapshot</small></article>
      </section>

      <aside className="boundary-ribbon">
        <span aria-hidden="true">i</span>
        <p><strong>Evidence boundary:</strong> these results describe planning scenarios. A city would need site inspections, local travel times and resident input before choosing locations.</p>
        <a href="#boundaries">Read the boundaries</a>
      </aside>

      <section className="section process" aria-labelledby="process-title">
        <div className="section-heading">
          <div><p className="section-kicker">From evidence to release</p><h2 id="process-title">Urban decisions with <em>an evidence trail.</em></h2></div>
          <p>The v0.8.1 archive includes 96 scenarios that required detailed evidence. Of these, 76 / 96 passed the checks, with 20 withheld. The four steps below explain how a case is evaluated.</p>
        </div>
        <div className="step-grid">
          {steps.map(([number, title, body]) => (
            <article key={number}><span>{number}</span><h3>{title}</h3><p>{body}</p></article>
          ))}
        </div>
      </section>

      <section className="section boundaries" id="boundaries" aria-labelledby="boundary-title">
        <div className="section-heading">
          <div><p className="section-kicker">Interpreting the evidence</p><h2 id="boundary-title">How to read <em>the results</em></h2></div>
          <p>If a plan fails a constraint, the report records the reason. A separate outcome identifies missing evidence.</p>
        </div>
        <div className="boundary-grid">
          <article><span>01</span><h3>Simulation ≠ observed impact</h3><p>Modeled draws remain conditional on the declared inputs and assumptions.</p></article>
          <article><span>02</span><h3>Optimization ≠ adoption</h3><p>A selected bounded option does not prove institutional approval or implementation.</p></article>
          <article><span>03</span><h3>Coverage ≠ readiness</h3><p>A city point or public-data screen does not establish a local intervention evidence base.</p></article>
          <article><span>04</span><h3>Tests ≠ policy validity</h3><p>Software verification establishes implementation behavior, not real-world effectiveness.</p></article>
        </div>
      </section>

      <section className="start-section" id="start" aria-labelledby="start-title">
        <div className="start-copy">
          <p className="section-kicker">Local setup</p>
          <h2 id="start-title">Reproduce the analysis</h2>
          <p>Install the repository, open the full local Evidence Explorer, or reproduce the bounded heat-access DecisionPack from committed inputs.</p>
          <div className="start-links">
            <a className="button primary" href={`${repository}/blob/main/PROJECT_GUIDE.md#start-in-three-steps`}>Open quickstart</a>
            <a className="button quiet" href={`${repository}/blob/main/examples/outputs/suffolk-heat-access/decision-brief.md`}>Read the DecisionPack brief</a>
          </div>
        </div>
        <div className="terminal" role="group" aria-label="Installation commands">
          <div className="terminal-head"><span /><span /><span /><small>local terminal</small></div>
          <pre><code>{`git clone ${repository}.git\ncd civicdecision-os\npython -m venv .venv\n. .venv/bin/activate\npython -m pip install -e '.[api]'\ncivicdecision serve --root .`}</code></pre>
          <p>Then open <strong>http://127.0.0.1:8000</strong></p>
        </div>
      </section>

      <footer>
        <div className="brand footer-brand"><span className="brand-mark" aria-hidden="true"><i /></span><span><strong>CivicDecision</strong><small>Evidence OS · v0.8.1</small></span></div>
        <p>Public-data reference implementation. No deployment, adoption, external review, or real-world impact is claimed.</p>
        <nav aria-label="Footer navigation"><a href={repository}>Repository</a><a href={`${repository}/tree/main/docs`}>Documentation</a><a href={`${repository}/blob/main/LICENSE`}>MIT License</a></nav>
      </footer>
    </main>
  );
}
