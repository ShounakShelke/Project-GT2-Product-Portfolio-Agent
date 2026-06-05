import { createFileRoute } from "@tanstack/react-router";
import { MacWorkstation } from "@/components/mac/MacWorkstation";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Project MAC26i (Multi-Agent Cognition)" },
      {
        name: "description",
        content:
          "AI research workstation for commercial vehicle product intelligence, source discovery, fact extraction, cross-verification, and trust-scored reports.",
      },
      { property: "og:title", content: "Project MAC26i (Multi-Agent Cognition)" },
      {
        property: "og:description",
        content: "AI-powered product intelligence research agent for commercial vehicles.",
      },
    ],
    links: [
      { rel: "preconnect", href: "https://fonts.googleapis.com" },
      { rel: "preconnect", href: "https://fonts.gstatic.com", crossOrigin: "" },
      {
        rel: "stylesheet",
        href: "https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap",
      },
    ],
  }),
  component: Index,
});

function Index() {
  return <MacWorkstation />;
}
