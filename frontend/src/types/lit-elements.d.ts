import type { DetailedHTMLProps, HTMLAttributes } from "react";

declare global {
  namespace JSX {
    interface IntrinsicElements {
      "document-status": DetailedHTMLProps<
        HTMLAttributes<HTMLElement> & { status?: string },
        HTMLElement
      >;
      "source-citation": DetailedHTMLProps<
        HTMLAttributes<HTMLElement> & {
          "citation-id"?: string;
          citationId?: string;
          filename?: string;
          chunkIndex?: number;
          pageNumber?: number | null;
          score?: number;
          excerpt?: string;
          expanded?: boolean;
        },
        HTMLElement
      >;
      "research-progress": DetailedHTMLProps<
        HTMLAttributes<HTMLElement> & {
          steps?: Array<{ label: string; status: string; detail: string }>;
        },
        HTMLElement
      >;
    }
  }
}

export {};

