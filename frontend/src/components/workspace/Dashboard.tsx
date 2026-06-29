import { Mail, Phone, Sparkles, LayoutDashboard, Search, GitCompare, FileText, Brain, Workflow, Bot, Briefcase, ShieldCheck, X, Network } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";
import { dashboardContent, pipelineStages, portfolioFeatures, renderDashboardMarkdown, sourceTiers } from "@/lib/dashboard-content";

const capabilityIcons = [Search, GitCompare, FileText, Brain, Workflow, Bot, Sparkles, LayoutDashboard];

function MarkdownBlock({ text }: { text: string }) {
  const blocks = renderDashboardMarkdown(text);
  return (
    <div className="space-y-3 text-sm leading-relaxed text-foreground/80">
      {blocks.map((block, index) => {
        if (block.type === "list") {
          return (
            <ul key={index} className="space-y-2">
              {block.items.map((item) => (
                <li key={item} className="flex gap-2 rounded-2xl border border-white/10 bg-white/5 p-3">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-primary" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          );
        }
        return <p key={index}>{block.text}</p>;
      })}
    </div>
  );
}

export function Dashboard() {
  const ws = useWorkspace();

  if (ws.activePanel !== "about") return null;

  const capabilityItems = renderDashboardMarkdown(dashboardContent.capabilities)
    .find((block) => block.type === "list")?.items ?? [];

  return (
    /* ── Backdrop ───────────────────────────────────────── */
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-6 animate-in fade-in duration-200"
      style={{ background: "oklch(0 0 0 / 0.70)", backdropFilter: "blur(12px)" }}
      onClick={(e) => { if (e.target === e.currentTarget) ws.setActivePanel(null); }}
      role="dialog"
      aria-modal="true"
      aria-label="About Product Portfolio Agent"
    >
      {/* ── Card ────────────────────────────────────────── */}
      <div className="glass-strong relative flex max-h-[88vh] w-full max-w-3xl flex-col overflow-hidden rounded-[28px] shadow-[var(--shadow-float)] border border-white/10 animate-in zoom-in-95 duration-300">
        {/* Close button */}
        <button
          type="button"
          onClick={() => ws.setActivePanel(null)}
          className="absolute right-4 top-4 z-10 grid h-8 w-8 place-items-center rounded-full bg-white/10 text-foreground/70 hover:bg-white/20 hover:text-foreground transition"
          aria-label="Close about"
        >
          <X className="h-4 w-4" />
        </button>

        {/* Scrollable content */}
        <div className="overflow-y-auto">
          {/* Hero */}
          <section className="relative overflow-hidden p-8 pb-6">
            <div className="absolute -right-16 -top-16 h-64 w-64 rounded-full bg-primary/10 blur-3xl pointer-events-none" />
            <div className="absolute -bottom-16 -left-8 h-64 w-64 rounded-full bg-primary/5 blur-3xl pointer-events-none" />
            <div className="relative">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-primary/15 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-primary border border-primary/20">
                <Sparkles className="h-3 w-3" /> Product Portfolio Agent
              </span>
              <h1 className="mt-4 text-4xl font-semibold leading-tight tracking-tight text-foreground">
                Commercial Vehicle Intelligence
              </h1>
              <div className="mt-3 max-w-xl text-sm text-muted-foreground">
                <MarkdownBlock text={dashboardContent.hero} />
              </div>
              <div className="mt-6 flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={() => { ws.togglePanel("portfolio"); }}
                  className="flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-[0_0_16px_oklch(0.72_0.18_210/0.4)] transition hover:opacity-90"
                >
                  <LayoutDashboard className="h-4 w-4" /> Generate Portfolio
                </button>
                <button
                  type="button"
                  onClick={() => { ws.togglePanel("graph"); }}
                  className="glass flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-semibold transition hover:bg-white/15 border border-white/10"
                >
                  <Network className="h-4 w-4" /> Knowledge Graph
                </button>
              </div>
            </div>
          </section>

          <div className="space-y-4 px-8 pb-8">
            {/* Source tiers */}
            <div className="glass rounded-3xl p-5 border border-white/10">
              <div className="flex items-start gap-3">
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-primary/15 text-primary">
                  <ShieldCheck className="h-4 w-4" />
                </span>
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-primary">Unified Multi-Tier Source Intelligence</h3>
                  <p className="mt-1 text-xs text-muted-foreground">DRAF uses five confidence-weighted source tiers to feed every research stage.</p>
                </div>
              </div>
              <ul className="mt-4 space-y-2">
                {sourceTiers.map((tier) => (
                  <li key={tier.tier} className="rounded-xl border border-white/10 bg-white/5 p-3">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-primary/15 px-2.5 py-0.5 text-[10px] font-semibold uppercase text-primary">{tier.tier}</span>
                      <span className="text-sm font-semibold text-foreground">{tier.label}</span>
                      <span className="ml-auto text-[11px] font-medium text-muted-foreground">Weight {tier.weight}</span>
                    </div>
                    <p className="mt-1.5 text-xs leading-relaxed text-foreground/70">{tier.detail}</p>
                  </li>
                ))}
              </ul>
            </div>

            {/* Portfolio generator */}
            <div className="glass rounded-3xl p-5 border border-white/10">
              <div className="flex items-start gap-3">
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-primary/15 text-primary">
                  <Briefcase className="h-4 w-4" />
                </span>
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-primary">Portfolio Generator</h3>
                  <p className="mt-1 text-xs text-muted-foreground">Enter any company name — no category selection required.</p>
                </div>
              </div>
              <ol className="mt-4 space-y-2">
                {portfolioFeatures.map((feature, index) => (
                  <li key={feature} className="flex gap-3 rounded-xl border border-white/10 bg-white/5 p-3 text-sm leading-relaxed text-foreground/80">
                    <span className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-primary/15 text-[11px] font-semibold text-primary">{index + 1}</span>
                    <span>{feature}</span>
                  </li>
                ))}
              </ol>
            </div>

            {/* Pipeline stages */}
            <div className="glass rounded-3xl p-5 border border-white/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-primary">DRAF Research Pipeline</h3>
              <p className="mt-1 text-xs text-muted-foreground">Eighteen orchestrated stages per query.</p>
              <ol className="mt-4 grid gap-2 sm:grid-cols-2">
                {pipelineStages.map((stage, index) => (
                  <li key={stage} className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/5 p-3 text-sm">
                    <span className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-primary/15 text-[11px] font-semibold text-primary">{index}</span>
                    <span className="font-medium text-foreground/80">{stage}</span>
                  </li>
                ))}
              </ol>
            </div>

            {/* AI capabilities */}
            <div className="glass rounded-3xl p-5 border border-white/10">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-primary">AI Capabilities</h3>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {capabilityItems.map((item, index) => {
                  const Icon = capabilityIcons[index % capabilityIcons.length];
                  const [title, ...rest] = item.split(" — ");
                  return (
                    <article key={item} className="flex gap-3 rounded-xl border border-white/10 bg-white/5 p-3">
                      <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-primary/15 text-primary">
                        <Icon className="h-4 w-4" />
                      </span>
                      <div className="min-w-0">
                        <div className="text-sm font-semibold text-foreground">{title}</div>
                        {rest.length > 0 && <div className="mt-0.5 text-xs text-muted-foreground">{rest.join(" — ")}</div>}
                      </div>
                    </article>
                  );
                })}
              </div>
            </div>

            {/* Developer footer */}
            <div className="glass-strong rounded-3xl p-6 text-center border border-white/10">
              <div className="text-[11px] uppercase tracking-wider text-muted-foreground">Developed by</div>
              <div className="mt-1 text-2xl font-semibold tracking-tight text-foreground">Shounak Shelke</div>
              <p className="mx-auto mt-2 max-w-md text-sm text-muted-foreground">
                Product Portfolio Agent — AI-powered commercial vehicle research, portfolio intelligence, and DOCX report generation.
              </p>
              <div className="mt-4 flex flex-wrap items-center justify-center gap-3 text-sm">
                <a href="tel:+919422940241" className="glass flex items-center gap-2 rounded-full px-4 py-2 transition hover:bg-white/15 border border-white/10 text-foreground/70">
                  <Phone className="h-3.5 w-3.5 text-primary" /> +91 9422940241
                </a>
                <a href="mailto:shelkeshounak1@gmail.com" className="glass flex items-center gap-2 rounded-full px-4 py-2 transition hover:bg-white/15 border border-white/10 text-foreground/70">
                  <Mail className="h-3.5 w-3.5 text-primary" /> shelkeshounak1@gmail.com
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
