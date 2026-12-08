import { LitElement, css, html } from "lit";
import { customElement, property } from "lit/decorators.js";

@customElement("document-status")
export class DocumentStatusElement extends LitElement {
  static styles = css`
    :host {
      display: inline-block;
    }
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 600;
      font-family: var(--font-sans, system-ui, sans-serif);
      text-transform: lowercase;
    }
    .dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background-color: currentColor;
    }
    .indexed,
    .completed {
      background-color: rgba(34, 197, 94, 0.16);
      color: var(--success, #22c55e);
    }
    .failed,
    .rejected {
      background-color: rgba(239, 68, 68, 0.16);
      color: var(--danger, #ef4444);
    }
    .processing,
    .skipped,
    .no_results,
    .cancelled {
      background-color: rgba(245, 158, 11, 0.16);
      color: var(--warning, #f59e0b);
    }
  `;

  @property({ type: String }) status = "processing";

  render() {
    const normalized = (this.status || "processing").toLowerCase();
    return html`
      <span class="pill ${normalized}" role="status" aria-label="Status: ${normalized}">
        <span class="dot" aria-hidden="true"></span>
        <span>${normalized}</span>
      </span>
    `;
  }
}

declare global {
  interface HTMLElementTagNameMap {
    "document-status": DocumentStatusElement;
  }
}

