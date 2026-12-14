"use client";

import { useEffect, useRef, useState } from "react";
import ColabLink from "./ColabLink";

export type GuideItem = {
  id: string;
  heading: string;
  title: string;
  explanation: string;
  section: number;
  prompt: string;
  code: string;
  check: string;
};

function Exercise({ item, colab }: { item: GuideItem; colab: string }) {
  const [copyStatus, setCopyStatus] = useState("Copy code");
  const code = useRef<HTMLElement>(null);

  useEffect(() => {
    if (copyStatus === "Copy code") return;
    const timer = window.setTimeout(() => setCopyStatus("Copy code"), 2500);
    return () => window.clearTimeout(timer);
  }, [copyStatus]);

  async function copy() {
    try {
      await navigator.clipboard.writeText(item.code);
      setCopyStatus("Copied");
    } catch {
      if (code.current) window.getSelection()?.selectAllChildren(code.current);
      setCopyStatus("Select and copy manually");
    }
  }

  return (
    <div className="border-t border-border p-5">
      <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-accent">
        <span aria-hidden="true" className="font-mono text-base leading-none">&lt;/&gt;</span>
        Code exercise
      </div>
      <p className="mt-2 text-sm leading-6">{item.prompt}</p>
      <p className="mt-2 text-xs leading-5 text-muted">
        Run through notebook section {item.section}, then paste this into a new cell.
      </p>
      <div className="mt-3 overflow-hidden rounded-lg bg-slate-950 text-slate-100">
        <div className="flex items-center justify-between border-b border-white/15 px-3 text-xs">
          <span className="font-mono text-slate-300">Python</span>
          <button type="button" onClick={copy} aria-live="polite" className="flex items-center gap-1.5 rounded py-2 pl-2 font-medium hover:text-sky-300 focus-visible:outline-offset-0">
            <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.3" aria-hidden="true">
              <rect x="5.5" y="5.5" width="8.5" height="9" rx="1.5" />
              <path d="M3 11H2.5A1.5 1.5 0 0 1 1 9.5v-7A1.5 1.5 0 0 1 2.5 1h7A1.5 1.5 0 0 1 11 2.5V3" />
            </svg>
            {copyStatus}
          </button>
        </div>
        <pre className="overflow-x-auto p-3 text-xs leading-5"><code ref={code}>{item.code}</code></pre>
      </div>
      <details className="my-4 text-sm">
        <summary className="cursor-pointer font-medium text-brand hover:underline">Check your result</summary>
        <p className="mt-2 leading-6">{item.check}</p>
      </details>
      <ColabLink href={colab} />
    </div>
  );
}

export default function TutorialGuide({ items, colab }: { items: GuideItem[]; colab: string }) {
  const [index, setIndex] = useState(0);
  const [expanded, setExpanded] = useState(false);
  const item = items[index];
  const panel = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const headings = items.map(({ id }) => document.getElementById(id));
    // Recheck on layout changes too, as notebook figures can load after a deep link.
    function update() {
      let active = 0;
      headings.forEach((heading, i) => {
        if (heading && heading.getBoundingClientRect().top <= Math.max(150, window.innerHeight * 0.25)) active = i;
      });
      setIndex(active);
    }
    const observer = new ResizeObserver(update);
    const article = document.getElementById("tutorial-text");
    if (article) observer.observe(article);
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
    return () => {
      observer.disconnect();
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
    };
  }, [items]);

  useEffect(() => {
    if (panel.current) panel.current.scrollTop = 0;
  }, [index]);

  return (
    <aside aria-label="Concepts and code exercises" className="sticky top-16 z-20 min-w-0 self-start overflow-hidden rounded-xl border border-border bg-surface shadow-sm lg:top-20 lg:z-auto lg:col-start-2 lg:row-start-1">
      <button
        type="button"
        className="flex w-full items-center justify-between gap-2 px-4 py-3 text-left text-sm font-semibold lg:hidden"
        aria-expanded={expanded}
        aria-controls="concept-panel"
        onClick={() => setExpanded(!expanded)}
      >
        <span className="truncate"><span className="text-brand">Concept &amp; code</span>{!expanded && ` · ${item.title}`}</span>
        <span className="text-lg leading-none" aria-hidden="true">{expanded ? "−" : "+"}</span>
      </button>
      <div id="concept-panel" ref={panel} className={`${expanded ? "block" : "hidden"} scroll-thin max-h-[min(78dvh,calc(100dvh-8rem))] overflow-y-auto lg:block lg:max-h-[calc(100dvh-6.25rem)]`}>
        <div className="bg-brand/[0.04] p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-brand">
              Concept {index + 1} of {items.length}
            </span>
            <div className="flex gap-1">
              {[-1, 1].map((step) => {
                const other = items[index + step];
                const direction = step === 1 ? "Next" : "Previous";
                return (
                  <a
                    key={step}
                    aria-label={other ? `${direction} concept, ${other.title}` : `${direction} concept`}
                    aria-disabled={!other}
                    href={other ? `#${other.id}` : undefined}
                    onClick={() => setExpanded(false)}
                    className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-border bg-surface hover:text-brand aria-disabled:pointer-events-none aria-disabled:opacity-30"
                  >
                    <svg aria-hidden="true" className={step === 1 ? "" : "rotate-180"} width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6"><path d="m6 3 5 5-5 5" /></svg>
                  </a>
                );
              })}
            </div>
          </div>
          <h2 className="mt-2 text-lg font-semibold tracking-tight">{item.title}</h2>
          <p className="mt-2 text-sm leading-6 text-fg/90">{item.explanation}</p>
        </div>
        <Exercise key={item.id} item={item} colab={colab} />
      </div>
    </aside>
  );
}
