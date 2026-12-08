import { describe, expect, it } from "vitest";
import "../src/lit";

describe("Lit Web Components", () => {
  it("renders <document-status> with Shadow DOM and status label", async () => {
    const el = document.createElement("document-status");
    el.setAttribute("status", "indexed");
    document.body.appendChild(el);
    await el.updateComplete;

    const pill = el.shadowRoot?.querySelector(".pill");
    expect(pill).not.toBeNull();
    expect(pill?.textContent).toContain("indexed");
    el.remove();
  });

  it("toggles <source-citation> and emits citation-toggle CustomEvent", async () => {
    const el = document.createElement("source-citation");
    el.citationId = "Source 1";
    el.filename = "arch.md";
    el.chunkIndex = 2;
    el.score = 0.88;
    el.excerpt = "FastAPI uses Pydantic.";
    document.body.appendChild(el);
    await el.updateComplete;

    let eventDetail: unknown = null;
    el.addEventListener("citation-toggle", (ev) => {
      eventDetail = (ev as CustomEvent).detail;
    });

    const btn = el.shadowRoot?.querySelector("button.toggle") as HTMLButtonElement;
    btn.click();
    await el.updateComplete;

    expect(el.shadowRoot?.querySelector(".excerpt")?.textContent).toBe(
      "FastAPI uses Pydantic."
    );
    expect(eventDetail).toEqual({ citationId: "Source 1", expanded: true });
    el.remove();
  });
});

