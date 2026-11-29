
import Link from "next/link";
import {
  BrainCircuit,
  LayoutDashboard,
  Files,
  MessageSquare,
  Settings,
  Search,
  Bell,
  Plus,
  ArrowUpRight,
  FileText,
  Clock3,
  CheckCircle2,
  UploadCloud,
  Sparkles,
} from "lucide-react";
import StatCard from "@/components/dashboard/StatCard";

const navigation = [
  { label: "Overview", href: "/", icon: LayoutDashboard, active: true },
  { label: "Documents", href: "/documents", icon: Files },
  { label: "AI Chat", href: "/chat", icon: MessageSquare },
];

const stats = [
  {
    label: "Total documents",
    value: "—",
    description: "Your knowledge base",
    icon: Files,
  },
  {
    label: "Processed chunks",
    value: "—",
    description: "Searchable text segments",
    icon: FileText,
  },
  {
    label: "Questions asked",
    value: "—",
    description: "Your AI conversations",
    icon: MessageSquare,
  },
];

export default function Home() {
  return (
    <div className="min-h-screen bg-[#F7F8FC] text-[#202238] md:flex">

      {/* Sidebar */}
      <aside className="flex w-full flex-col bg-[#191B2E] px-5 py-6 text-white md:fixed md:inset-y-0 md:w-64">

        <div className="mb-10 flex items-center gap-3">
          <div className="rounded-xl bg-[#7165E8] p-2.5">
            <BrainCircuit size={24} />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">Knowly</h1>
            <p className="text-xs text-slate-400">Your knowledge workspace</p>
          </div>
        </div>

        <p className="mb-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
          Workspace
        </p>

        <nav className="flex gap-2 md:flex-col">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <Link
                key={item.label}
                href={item.href}
                className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
                  item.active
                    ? "bg-[#7165E8] font-medium text-white"
                    : "text-slate-400 hover:bg-white/5 hover:text-white"
                }`}
              >
                <Icon size={18} />
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="mt-8 hidden md:block">
          <p className="mb-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
            Preferences
          </p>
          <Link
            href="/settings"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 transition hover:bg-white/5 hover:text-white"
          >
            <Settings size={18} />
            Settings
          </Link>
        </div>

        <div className="mt-auto hidden rounded-2xl border border-white/10 bg-white/5 p-4 md:block">
          <div className="mb-3 flex items-center gap-2 text-sm font-medium">
            <Sparkles size={16} className="text-[#A99FFF]" />
            Knowly AI
          </div>
          <p className="text-xs leading-5 text-slate-400">
            Your documents, connected to intelligent answers.
          </p>
        </div>
      </aside>

      {/* Main content */}
      <main className="min-w-0 flex-1 p-5 md:ml-64 md:p-10">

        {/* Top bar */}
        <header className="mb-10 flex items-center justify-between gap-4">
          <div>
            <p className="text-sm text-slate-500">Workspace / Overview</p>
            <h2 className="mt-1 text-2xl font-bold tracking-tight md:text-3xl">
              Dashboard
            </h2>
          </div>

          <div className="flex items-center gap-3">
            <button
              aria-label="Search"
              className="rounded-xl border border-slate-200 bg-white p-2.5 text-slate-500 hover:bg-slate-50"
            >
              <Search size={19} />
            </button>
            <button
              aria-label="Notifications"
              className="rounded-xl border border-slate-200 bg-white p-2.5 text-slate-500 hover:bg-slate-50"
            >
              <Bell size={19} />
            </button>
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-[#E9E6FF] text-sm font-bold text-[#7165E8]">
              K
            </div>
          </div>
        </header>

        {/* Welcome section */}
        <section className="mb-8 flex flex-col justify-between gap-5 rounded-3xl bg-gradient-to-r from-[#292B50] to-[#5146A5] p-7 text-white md:flex-row md:items-center md:p-9">
          <div>
            <div className="mb-3 flex items-center gap-2 text-sm text-violet-200">
              <Sparkles size={16} />
              Your AI-powered knowledge space
            </div>
            <h3 className="text-2xl font-bold md:text-3xl">
              Welcome to Knowly.
            </h3>
            <p className="mt-2 max-w-lg text-sm leading-6 text-violet-100/80">
              Bring your documents together and turn information into
              meaningful answers.
            </p>
          </div>

          <Link
            href="/documents"
            className="inline-flex w-fit items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold text-[#5146A5] transition hover:bg-violet-50"
          >
            <Plus size={18} />
            Add documents
          </Link>
        </section>

        {/* Statistics */}
        <section className="mb-9">
          <div className="mb-4">
            <h3 className="text-lg font-bold">Knowledge overview</h3>
            <p className="mt-1 text-sm text-slate-500">
              A snapshot of your workspace.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
           {stats.map((stat) => (
              <StatCard
                key={stat.label}
                title={stat.label}
                value={Number(stat.value === "—" ? 0 : stat.value)}
                description={stat.description}
              />
            ))}
          </div>
        </section>

        {/* Quick actions and activity */}
        <section className="grid gap-5 xl:grid-cols-5">

          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm xl:col-span-2">
            <h3 className="font-bold">Quick actions</h3>
            <p className="mt-1 text-sm text-slate-500">
              Get started with your knowledge base.
            </p>

            <div className="mt-6 space-y-3">
              <Link
                href="/documents"
                className="flex items-center justify-between rounded-xl border border-slate-200 p-4 transition hover:border-[#B9B0FF] hover:bg-[#FAF9FF]"
              >
                <div className="flex items-center gap-3">
                  <div className="rounded-lg bg-[#F0EEFF] p-2.5 text-[#7165E8]">
                    <UploadCloud size={19} />
                  </div>
                  <div>
                    <p className="text-sm font-semibold">Upload documents</p>
                    <p className="text-xs text-slate-400">
                      Add files to your knowledge base
                    </p>
                  </div>
                </div>
                <ArrowUpRight size={17} className="text-slate-400" />
              </Link>

              <Link
                href="/chat"
                className="flex items-center justify-between rounded-xl border border-slate-200 p-4 transition hover:border-[#B9B0FF] hover:bg-[#FAF9FF]"
              >
                <div className="flex items-center gap-3">
                  <div className="rounded-lg bg-[#F0EEFF] p-2.5 text-[#7165E8]">
                    <MessageSquare size={19} />
                  </div>
                  <div>
                    <p className="text-sm font-semibold">Ask Knowly AI</p>
                    <p className="text-xs text-slate-400">
                      Get answers from your documents
                    </p>
                  </div>
                </div>
                <ArrowUpRight size={17} className="text-slate-400" />
              </Link>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm xl:col-span-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-bold">Recent activity</h3>
                <p className="mt-1 text-sm text-slate-500">
                  Your latest workspace updates.
                </p>
              </div>
              <Clock3 size={19} className="text-slate-400" />
            </div>

            <div className="flex min-h-48 flex-col items-center justify-center text-center">
              <div className="mb-3 rounded-2xl bg-slate-50 p-4 text-slate-400">
                <FileText size={26} />
              </div>
              <p className="text-sm font-semibold">Nothing here yet</p>
              <p className="mt-1 max-w-xs text-xs leading-5 text-slate-400">
                Your document activity will appear here once you start
                uploading files.
              </p>
              <div className="mt-4 flex items-center gap-1 text-xs text-emerald-600">
                <CheckCircle2 size={14} />
                Workspace ready
              </div>
            </div>
          </div>
        </section>

        <footer className="mt-10 border-t border-slate-200 pt-5 text-center text-xs text-slate-400">
          Knowly · Your knowledge, intelligently connected.
        </footer>
      </main>
    </div>
  );
}
