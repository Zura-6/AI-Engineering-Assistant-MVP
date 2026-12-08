import { LitElement, css, html } from "lit";
import { customElement, property } from "lit/decorators.js";

@customElement("source-citation")
export class SourceCitationElement extends LitElement {
  static styles = css`
    :host {
      display: block;
    }
    .card {
      background-color: var(--bg-secondary, #161b22);
      border: 1px solid var(--border-color, #30363d);
      border-radius: 8px;
      overflow: hidden;
      font-family: var(--font-sans, system-ui, sans-serif);
      color: var(--text-primary, #e6edf3);
    }
    .toggle {
      width: 100%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 8px 10px;
      font-size: 12.5px;
      gap: 10px;
      background: none;
      border: none;
      color: inherit;
      cursor: pointer;
      text-align: left;
    }
    .toggle:hover {
      background-color: var(--bg-hover, #262e3a);
    }
    .title {
      display: flex;
      align-items: center;
      gap: 6px;
      font-weight: 500;
    }
    .meta {
      color: var(--text-muted, #6e7681);
      font-size: 12px;
      white-space: nowrap;
    }
    .excerpt {
      padding: 8px 12px 10px;
      border-top: 1px solid var(--border-color, #30363d);
      font-size: 12.5px;
      color: var(--text-secondary, #9da7b3);
      white-space: pre-wrap;
      margin: 0;
      line-height: 1.5;
    }
  `;

  @property({ type: String }) citationId = "Source 1";
  @property({ type: String }) filename = "";
  @property({ type: Number }) chunkIndex = 0;
  @property({ type: Number }) pageNumber: number | null = null;
  @property({ type: Number }) score = 0;
  @property({ type: String }) excerpt = "";
  @property({ type: Boolean }) expanded = false;

  private handleToggle() {
    this.expanded = !this.expanded;
    this.dispatchEvent(
      new CustomEvent("citation-toggle", {
        detail: { citationId: this.citationId, expanded: this.expanded },
        bubbles: true,
        composed: true,
      })
    );
  }

  render() {
    const scorePct = `${Math.round(Math.max(0, Math.min(1, this.score)) * 100)}%`;
    const pagePrefix = this.pageNumber !== null ? `Page ${this.pageNumber} · ` : "";

    return html`
      <div class="card">
        <button
          type="button"
          class="toggle"
          aria-expanded=${this.expanded ? "true" : "false"}
          @click=${this.handleToggle}
        >
          <span class="title">
            <span>${this.expanded ? "▾" : "▸"}</span>
            <strong>[${this.citationId}]</strong>
            <span>${this.filename}</span>
          </span>
          <span class="meta">${pagePrefix}Chunk ${this.chunkIndex} · Score ${scorePct}</span>
        </button>
        ${this.expanded ? html`<p class="excerpt">${this.excerpt}</p>` : null}
      </div>
    `;
  }
}

declare global {
  interface HTMLElementTagNameMap {
    "source-citation": SourceCitationElement;
  }
}

