import { LitElement, css, html } from "lit";
import { customElement, property } from "lit/decorators.js";

export interface ProgressStepItem {
  label: string;
  status: string;
  detail: string;
}

@customElement("research-progress")
export class ResearchProgressElement extends LitElement {
  static styles = css`
    :host {
      display: block;
    }
    .timeline {
      display: flex;
      flex-direction: column;
      gap: 10px;
      font-family: var(--font-sans, system-ui, sans-serif);
      color: var(--text-primary, #e6edf3);
    }
    .step {
      display: flex;
      gap: 10px;
      align-items: flex-start;
      padding: 8px 10px;
      border-radius: 8px;
      background-color: var(--bg-primary, #0d1117);
      border: 1px solid var(--border-color, #30363d);
    }
    .badge {
      font-size: 11px;
      padding: 2px 7px;
      border-radius: 999px;
      font-weight: 600;
      background-color: rgba(59, 130, 246, 0.16);
      color: var(--accent, #3b82f6);
    }
    .title {
      font-weight: 600;
      font-size: 13px;
    }
    .detail {
      color: var(--text-secondary, #9da7b3);
      font-size: 12.5px;
      margin-top: 2px;
    }
  `;

  @property({ type: Array }) steps: ProgressStepItem[] = [];

  render() {
    return html`
      <div class="timeline" role="list" aria-label="Research execution timeline">
        ${this.steps.map(
          (step) => html`
            <div class="step" role="listitem">
              <span class="badge">${step.status}</span>
              <div>
                <div class="title">${step.label}</div>
                <div class="detail">${step.detail}</div>
              </div>
            </div>
          `
        )}
      </div>
    `;
  }
}

declare global {
  interface HTMLElementTagNameMap {
    "research-progress": ResearchProgressElement;
  }
}

