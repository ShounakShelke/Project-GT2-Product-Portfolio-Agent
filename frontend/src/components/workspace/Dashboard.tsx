import { Mail, MessageCircle, Phone, Sparkles, LayoutDashboard, Search, GitCompare, FileText, Brain, Workflow, Bot, Briefcase, ShieldCheck } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";
import { dashboardContent, pipelineStages, portfolioFeatures, renderDashboardMarkdown, sourceTiers } from "@/lib/dashboard-content";

const capabilityIcons = [Search, GitCompare, FileText, Brain, Workflow, Bot, Sparkles, LayoutDashboard];

function MarkdownBlock({ text }: { text: string }) {
  const blocks = renderDashboardMarkdown(text);
  return (
    <div className="space-y-3 text-sm leading-relaxed text-foreground/85">
      {blocks.map((block, index) => {
        if (block.type === "list") {
          return (
            <ul key={index} className="space-y-2">
              {block.items.map((item) => (
                <li key={item} className="flex gap-2 rounded-2xl border border-border/40 bg-white/30 p-3">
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

  const capabilityItems = renderDashboardMarkdown(dashboardContent.capabilities)
    .find((block) => block.type === "list")?.items ?? [];

  return (
    <main className="mx-auto max-w-6xl px-6 pb-16 pt-24">
      <section className="glass-strong relative overflow-hidden rounded-[28px] p-10 shadow-[var(--shadow-soft)]">
        <div className="absolute -right-20 -top-20 h-72 w-72 rounded-full bg-primary/15 blur-3xl" />
        <div className="absolute -bottom-24 -left-10 h-72 w-72 rounded-full bg-card/40 blur-3xl" />
        <div className="relative">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-primary/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-primary">
            <Sparkles className="h-3 w-3" /> Product Portfolio Agent
          </span>
          <h1 className="mt-5 max-w-3xl text-5xl font-semibold leading-[1.05] tracking-tight">
            Product Portfolio Agent
          </h1>
          <div className="mt-3 max-w-2xl space-y-2 text-base text-muted-foreground">
            <MarkdownBlock text={dashboardContent.hero} />
          </div>
          <div className="mt-7 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={() => ws.togglePanel("chat")}
              className="flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-[var(--shadow-soft)] transition hover:opacity-90"
            >
              <MessageCircle className="h-4 w-4" /> Start Chatting
            </button>
            <button
              type="button"
              onClick={() => ws.togglePanel("portfolio")}
              className="glass flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-semibold transition hover:bg-white/80"
            >
              <LayoutDashboard className="h-4 w-4" /> Generate Portfolio
            </button>
          </div>
        </div>
      </section>

      <section className="mt-8 grid gap-4 lg:grid-cols-2">
        <div className="glass rounded-3xl p-6">
          <div className="flex items-start gap-3">
            <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-primary/10 text-primary">
              <ShieldCheck className="h-4 w-4" />
            </span>
            <div>
              <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">Unified Multi-Tier Source Intelligence</h3>
              <p className="mt-1 text-xs text-muted-foreground">
                DRAF uses five confidence-weighted source tiers to feed every research stage.
              </p>
            </div>
          </div>
          <ul className="mt-5 space-y-3">
            {sourceTiers.map((tier) => (
              <li key={tier.tier} className="rounded-2xl border border-border/40 bg-white/30 p-4">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-full bg-primary/10 px-2.5 py-0.5 text-[10px] font-semibold uppercase text-primary">
                    {tier.tier}
                  </span>
                  <span className="text-sm font-semibold">{tier.label}</span>
                  <span className="ml-auto text-[11px] font-medium text-muted-foreground">Weight {tier.weight}</span>
                </div>
                <p className="mt-2 text-sm leading-relaxed text-foreground/82">{tier.detail}</p>
              </li>
            ))}
          </ul>
          <p className="mt-4 rounded-2xl border border-border/40 bg-white/25 px-4 py-3 text-xs leading-relaxed text-muted-foreground">
            Every portfolio field reflects registry evidence with source confidence tier on every fact.
          </p>
        </div>

        <div className="space-y-4">
          <div className="glass rounded-3xl p-6">
            <div className="flex items-start gap-3">
              <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-primary/10 text-primary">
                <Briefcase className="h-4 w-4" />
              </span>
              <div>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">Portfolio Generator</h3>
                <p className="mt-1 text-xs text-muted-foreground">Enter any company name — no category selection required.</p>
              </div>
            </div>
            <p className="mt-4 text-sm text-foreground/82">
              When you enter a company name in the Portfolio Generator, DRAF will:
            </p>
            <ol className="mt-4 space-y-2.5">
              {portfolioFeatures.map((feature, index) => (
                <li key={feature} className="flex gap-3 rounded-2xl border border-border/40 bg-white/30 p-3 text-sm leading-relaxed">
                  <span className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-primary/10 text-[11px] font-semibold text-primary">
                    {index + 1}
                  </span>
                  <span>{feature}</span>
                </li>
              ))}
            </ol>
          </div>

          <div className="glass rounded-3xl p-6">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">LLM Hub</h3>
            <div className="mt-3">
              <MarkdownBlock text={dashboardContent.llmHub} />
            </div>
          </div>
        </div>
      </section>

      <section className="mt-8 glass rounded-3xl p-6">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">DRAF Research Pipeline</h3>
        <p className="mt-1 text-xs text-muted-foreground">
          Eighteen orchestrated stages per query — discovery, extraction, validation, reasoning, and reporting.
        </p>
        <ol className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {pipelineStages.map((stage, index) => (
            <li key={stage} className="flex items-center gap-3 rounded-2xl border border-border/40 bg-white/30 p-3 text-sm">
              <span className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-primary/10 text-[11px] font-semibold text-primary">
                {index}
              </span>
              <span className="font-medium">{stage}</span>
            </li>
          ))}
        </ol>
      </section>

      <section className="mt-8 glass rounded-3xl p-6">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">AI Capabilities</h3>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {capabilityItems.map((item, index) => {
            const Icon = capabilityIcons[index % capabilityIcons.length];
            const [title, ...rest] = item.split(" — ");
            return (
              <article key={item} className="flex gap-3 rounded-2xl border border-border/40 bg-white/30 p-4">
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-primary/10 text-primary">
                  <Icon className="h-4 w-4" />
                </span>
                <div className="min-w-0">
                  <div className="text-sm font-semibold">{title}</div>
                  {rest.length > 0 && <div className="mt-1 text-xs text-muted-foreground">{rest.join(" — ")}</div>}
                </div>
              </article>
            );
          })}
        </div>
      </section>

      <section className="mt-8 glass-strong rounded-3xl p-8 text-center">
        <div className="text-[11px] uppercase tracking-wider text-muted-foreground">Developed by</div>
        <div className="mt-1 text-2xl font-semibold tracking-tight">Shounak Shelke</div>
        <p className="mx-auto mt-3 max-w-xl text-sm text-muted-foreground">
          Product Portfolio Agent — AI-powered commercial vehicle research, portfolio intelligence, and DOCX report generation.
        </p>
        <div className="mt-4 flex flex-wrap items-center justify-center gap-3 text-sm">
          <a href="tel:+919422940241" className="glass flex items-center gap-2 rounded-full px-4 py-2 transition hover:bg-white/80">
            <Phone className="h-3.5 w-3.5 text-primary" /> +91 9422940241
          </a>
          <a href="mailto:shelkeshounak1@gmail.com" className="glass flex items-center gap-2 rounded-full px-4 py-2 transition hover:bg-white/80">
            <Mail className="h-3.5 w-3.5 text-primary" /> shelkeshounak1@gmail.com
          </a>
        </div>
      </section>
    </main>
  );
}
