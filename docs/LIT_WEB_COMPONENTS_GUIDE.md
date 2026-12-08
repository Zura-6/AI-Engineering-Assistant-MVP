# Lit Web Components Guide

## 1. What Are Web Components & Lit?
- **Web Components** are browser-native custom HTML elements (`<document-status>`, `<source-citation>`, `<research-progress>`) with **Shadow DOM** style encapsulation.
- **Lit** (`frontend/src/lit/`) is a lightweight (~5KB) library that adds reactive properties (`@property`) and declarative `html` templates on top of standard Custom Elements.

## 2. Why Use Lit for These Components Instead of React?
We chose Lit for **leaf design-system primitives** (`document-status.ts`, `source-citation.ts`, `research-progress.ts`) because:
1. Shadow DOM guarantees their styles never leak or break regardless of host framework CSS.
2. They are portable across React, Vue, or plain HTML.
3. Stateful page orchestration remains in React (`App.tsx`, `ResearchPage.tsx`) where React hooks excel.

## 3. React + TypeScript Integration
- `frontend/src/main.tsx` imports `./lit` once to register the custom elements globally.
- `frontend/src/types/lit-elements.d.ts` declares `JSX.IntrinsicElements` so TypeScript validates `<document-status status={doc.status} />` in TSX files.
- `source-citation.ts` communicates outward via standard DOM `CustomEvent("citation-toggle", { bubbles: true, composed: true })`.

