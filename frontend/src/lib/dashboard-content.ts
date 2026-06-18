import heroMd from "@/content/dashboard/hero.md?raw";

import llmHubMd from "@/content/dashboard/llm-hub.md?raw";

import capabilitiesMd from "@/content/dashboard/capabilities.md?raw";



export const dashboardContent = {

  hero: heroMd,

  llmHub: llmHubMd,

  capabilities: capabilitiesMd,

};



export const sourceTiers = [

  {

    tier: "Tier 1",

    label: "Official OEM",

    detail: "Press releases, brochures, tatamotors.com, ashokleyland.com",

    weight: "95–100",

  },

  {

    tier: "Tier 2",

    label: "Government",

    detail: "Vahan Dashboard, MoRTH, ICAT, ARAI, .gov.in",

    weight: "90",

  },

  {

    tier: "Tier 3",

    label: "Commercial CV",

    detail: "Cardekho Trucks, Truck Junction, 91Trucks, TrucksBuses",

    weight: "73–80",

  },

  {

    tier: "Tier 4",

    label: "Dealer",

    detail: "Authorized dealer pages and local price sheets",

    weight: "65",

  },

  {

    tier: "Tier 5",

    label: "LLM Inference",

    detail: "Gemini/Groq internally generated estimations when gaps remain",

    weight: "50–55",

  },

] as const;



export const portfolioFeatures = [

  "Discover and extract the OEM lineup automatically from the company name you enter",

  "Group vehicles by category (SCV → HCV, Bus, EV, Upcoming)",

  "Show 8 columns per vehicle: Image, Name, Application, Price, Payload, GVW, Passengers, Range",

  "Apply zero-placeholder policy — every field reflects registry evidence or LLM-backed estimates",

  "Attach source confidence tier on every fact",

  "Download or preview the generated DOCX directly from the Portfolio panel",

] as const;



export const pipelineStages = [

  "Query Classification",

  "Research Planning",

  "Source Discovery",

  "Web Reading",

  "PDF Reading",

  "Fact Extraction",

  "Field Recovery",

  "Validation",

  "Conflict Resolution",

  "Registry Persistence",

  "Knowledge Graph Update",

  "Retrieval Assembly",

  "Response Style Classification",

  "Competitive Analysis",

  "Procurement Analysis",

  "Decision Synthesis",

  "Report Generation",

  "Final Answer Generation",

] as const;



/** Lightweight markdown renderer for dashboard info blocks. */

export function renderDashboardMarkdown(text: string) {

  return text

    .trim()

    .split(/\n\n+/)

    .map((block) => {

      const lines = block.split("\n").filter(Boolean);

      if (lines.every((line) => line.startsWith("- "))) {

        return {

          type: "list" as const,

          items: lines.map((line) => line.replace(/^-\s*/, "").replace(/\*\*([^*]+)\*\*/g, "$1")),

        };

      }

      return {

        type: "paragraph" as const,

        text: block.replace(/\*\*([^*]+)\*\*/g, "$1"),

      };

    });

}


