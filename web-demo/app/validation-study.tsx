"use client";
import { useEffect } from "react";
export function ValidationStudy() {
  useEffect(() => {
    if (document.getElementById("validation-module")) return;
    const script = document.createElement("script");
    script.id = "validation-module";
    script.type = "module";
    script.src = "/study.js";
    document.head.appendChild(script);
  }, []);
  return (
    <>
      {" "}
      <link rel="stylesheet" href="/study.css" />{" "}
      <div id="study-pending" popover="auto">
        <span role="status">Opening study…</span>
        <a href="?study=worst-case">Reload study</a>
      </div>
      <section className="study-shelf" aria-labelledby="study-entry">
        <img
          loading="lazy"
          width="1200"
          height="630"
          src="/og.png"
          alt="Lowest group coverage across scenarios. A plan chosen for the toughest conditions raises the weaker group’s worst coverage from 16.02% to 22.65%. Under ideal conditions, total coverage falls from 49.94% to 40.29%."
        />
        <div>
          <span className="study-kicker">Suffolk County · 24,531 possible pairs</span>
          <h2 id="study-entry">Which two sites hold up under pressure?</h2>
          <p>
            A plan chosen for the toughest conditions raises the weaker group’s worst coverage from
            16.02% to 22.65%. Under ideal conditions, total coverage falls from 49.94% to 40.29%.
          </p>
          <button
            type="button"
            data-study-open="entry"
            popoverTarget="study-pending"
            popoverTargetAction="show"
            aria-haspopup="dialog"
          >
            Explore the evidence
          </button>
        </div>
      </section>{" "}
    </>
  );
}
