
"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import API_BASE_URL from "@/lib/api";

import {
  LayoutDashboard,
  Files,
  MessageSquare,
  Settings,
  Plus,
  FileText,
  Sparkles,
  ArrowUpRight,
  CheckCircle2,
  AlertCircle,
  BrainCircuit,
} from "lucide-react";

type RecentDocument = {
  id: string;
  filename: string;
  file_type: string;
  status: string;
  created_at: string;
};

type DashboardStats = {
  total_documents: number;
  embedded_documents: number;
  total_chunks: number;
  recent_documents: RecentDocument[];
};

const navigation = [
  { label: "Overview", href: "/", icon: LayoutDashboard },
  { label: "Documents", href: "/documents", icon: Files },
  { label: "AI Chat", href: "/chat", icon: MessageSquare },
];

export default function DashboardPage() {
  const [dashboardData, setDashboardData] =
    useState<DashboardStats | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboardStats = useCallback(async () => {
    try {
      setError("");

      const response = await fetch(
        `${API_BASE_URL}/dashboard/stats`
      );

      if (!response.ok) {
        throw new Error("Unable to load dashboard statistics.");
      }

      const data: DashboardStats = await response.json();

      setDashboardData(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboardStats();

    function handleVisibilityChange() {
      if (document.visibilityState === "visible") {
        fetchDashboardStats();
      }
    }

    document.addEventListener(
      "visibilitychange",
      handleVisibilityChange
    );

    return () => {
      document.removeEventListener(
        "visibilitychange",
        handleVisibilityChange
      );
    };
  }, [fetchDashboardStats]);

  const stats = [
    {
      label: "Total documents",
      value: dashboardData?.total_documents ?? 0,
      description: "Documents in your knowledge base",
      icon: Files,
    },
    {
      label: "Embedded documents",
      value: dashboardData?.embedded_documents ?? 0,
      description: "Successfully processed documents",
      icon: CheckCircle2,
    },
    {
      label: "Processed chunks",
      value: dashboardData?.total_chunks ?? 0,
      description: "Searchable text segments",
      icon: FileText,
    },
  ];

  return (
    <div className="min-h-screen bg-[#F7F8FC] text-[#191B2E]">
      <div className="flex min-h-screen">

        {/* Sidebar */}
        <aside className="hidden w-64 shrink-0 border-r border-gray-200 bg-white px-5 py-7 lg:flex lg:flex-col">
          <Link href="/" className="mb-12 flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#7165E8] text-white">
              <BrainCircuit size={23} />
            </div>

            <div>
              <h1 className="text-xl font-bold tracking-tight">
                Knowly
              </h1>
              <p className="text-xs text-gray-500">
                Your AI knowledge base
              </p>
            </div>
          </Link>

          <p className="mb-4 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400">
            Workspace
          </p>

          <nav className="space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon;
              const active = item.href === "/";

              return (
                <Link
                  key={item.label}
                  href={item.href}
                  className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium transition ${
                    active
                      ? "bg-[#7165E8]/10 text-[#7165E8]"
                      : "text-gray-600 hover:bg-gray-100"
                  }`}
                >
                  <Icon size={19} />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="mt-auto rounded-2xl bg-[#191B2E] p-5 text-white">
            <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-white/10">
              <Sparkles size={19} />
            </div>

            <h3 className="font-semibold">Ask your knowledge base</h3>
            <p className="mt-2 text-xs leading-5 text-gray-300">
              Get answers from your uploaded documents using AI.
            </p>

            <Link
              href="/chat"
              className="mt-4 flex items-center justify-between rounded-lg bg-[#7165E8] px-3 py-2 text-sm font-medium hover:bg-[#6256D6]"
            >
              Start chatting
              <ArrowUpRight size={16} />
            </Link>
          </div>
        </aside>

        {/* Main content */}
        <main className="min-w-0 flex-1">

          {/* Top bar */}
          <header className="flex h-20 items-center justify-between border-b border-gray-200 bg-white px-6 lg:px-10">
            <div>
              <p className="text-sm text-gray-500">
                Workspace
              </p>
              <h2 className="text-lg font-semibold">
                Overview
              </h2>
            </div>

            <div className="flex items-center gap-3">
              <span className="hidden text-sm text-gray-500 sm:block">
                Knowly Workspace
              </span>
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-[#7165E8]/10 font-semibold text-[#7165E8]">
                K
              </div>
            </div>
          </header>

          <div className="mx-auto max-w-7xl space-y-8 px-6 py-8 lg:px-10">

            {/* Welcome banner */}
            <section className="relative overflow-hidden rounded-3xl bg-[#191B2E] p-8 text-white md:p-10">
              <div className="relative z-10 max-w-2xl">
                <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1.5 text-xs font-medium text-purple-200">
                  <Sparkles size={14} />
                  Your AI-powered knowledge workspace
                </div>

                <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
                  Welcome to Knowly
                </h1>

                <p className="mt-4 max-w-xl text-sm leading-7 text-gray-300 md:text-base">
                  Upload your documents, build your knowledge base,
                  and get intelligent answers grounded in your data.
                </p>

                <div className="mt-7 flex flex-wrap gap-3">
                  <Link
                    href="/documents"
                    className="inline-flex items-center gap-2 rounded-xl bg-[#7165E8] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#6256D6]"
                  >
                    <Plus size={17} />
                    Upload documents
                  </Link>

                  <Link
                    href="/chat"
                    className="inline-flex items-center gap-2 rounded-xl border border-white/20 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
                  >
                    <MessageSquare size={17} />
                    Ask Knowly
                  </Link>
                </div>
              </div>

              <div className="pointer-events-none absolute -right-16 -top-24 h-80 w-80 rounded-full border-[40px] border-[#7165E8]/20" />
              <div className="pointer-events-none absolute -bottom-36 right-36 h-72 w-72 rounded-full bg-[#7165E8]/20 blur-3xl" />
            </section>

            {/* Error message */}
            {error && (
              <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
                <AlertCircle size={19} className="mt-0.5 shrink-0" />
                <div>
                  <p className="font-semibold">
                    Dashboard data could not be loaded
                  </p>
                  <p className="mt-1">{error}</p>
                  <p className="mt-1 text-xs">
                    Check that your FastAPI backend is running.
                  </p>
                </div>
              </div>
            )}

            {/* Statistics */}
            <section>
              <div className="mb-5">
                <h2 className="text-lg font-bold">
                  Knowledge base statistics
                </h2>
                <p className="mt-1 text-sm text-gray-500">
                  An overview of your uploaded and processed content.
                </p>
              </div>

              <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
                {stats.map((stat) => {
                  const Icon = stat.icon;

                  return (
                    <div
                      key={stat.label}
                      className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm"
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-sm font-medium text-gray-500">
                          {stat.label}
                        </p>

                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#7165E8]/10 text-[#7165E8]">
                          <Icon size={20} />
                        </div>
                      </div>

                      <h3 className="mt-5 text-3xl font-bold tracking-tight">
                        {loading ? "—" : stat.value}
                      </h3>

                      <p className="mt-2 text-xs text-gray-500">
                        {stat.description}
                      </p>
                    </div>
                  );
                })}
              </div>
            </section>

            {/* Recent documents and quick actions */}
            <div className="grid gap-6 xl:grid-cols-3">

              {/* Recent documents */}
              <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm xl:col-span-2">
                <div className="mb-6 flex items-center justify-between">
                  <div>
                    <h2 className="font-bold">
                      Recent documents
                    </h2>
                    <p className="mt-1 text-xs text-gray-500">
                      Your latest knowledge base additions
                    </p>
                  </div>

                  <Link
                    href="/documents"
                    className="text-sm font-semibold text-[#7165E8] hover:underline"
                  >
                    View all
                  </Link>
                </div>

                {loading ? (
                  <p className="py-8 text-center text-sm text-gray-500">
                    Loading documents...
                  </p>
                ) : dashboardData?.recent_documents.length ? (
                  <div className="space-y-4">
                    {dashboardData.recent_documents.map((document) => (
                      <div
                        key={document.id}
                        className="flex items-center justify-between gap-4 border-b border-gray-100 pb-4 last:border-0 last:pb-0"
                      >
                        <div className="flex min-w-0 items-center gap-3">
                          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#7165E8]/10 text-[#7165E8]">
                            <FileText size={20} />
                          </div>

                          <div className="min-w-0">
                            <p className="truncate text-sm font-semibold text-gray-800">
                              {document.filename}
                            </p>

                            <p className="mt-1 text-xs text-gray-500">
                              {document.file_type.toUpperCase()} ·{" "}
                              {new Date(
                                document.created_at
                              ).toLocaleDateString()}
                            </p>
                          </div>
                        </div>

                        <span className="shrink-0 rounded-full bg-green-50 px-3 py-1.5 text-xs font-medium capitalize text-green-700">
                          {document.status}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="py-10 text-center">
                    <Files
                      size={30}
                      className="mx-auto text-gray-300"
                    />
                    <p className="mt-3 text-sm text-gray-500">
                      No documents uploaded yet.
                    </p>
                    <Link
                      href="/documents"
                      className="mt-3 inline-block text-sm font-semibold text-[#7165E8]"
                    >
                      Upload your first document
                    </Link>
                  </div>
                )}
              </section>

              {/* Quick actions */}
              <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
                <h2 className="font-bold">Quick actions</h2>
                <p className="mt-1 text-xs text-gray-500">
                  Continue working with Knowly
                </p>

                <div className="mt-6 space-y-3">
                  <Link
                    href="/documents"
                    className="flex items-center gap-3 rounded-xl border border-gray-200 p-4 transition hover:border-[#7165E8] hover:bg-[#7165E8]/5"
                  >
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-50 text-[#7165E8]">
                      <Plus size={20} />
                    </div>

                    <div>
                      <p className="text-sm font-semibold">
                        Add documents
                      </p>
                      <p className="mt-1 text-xs text-gray-500">
                        Expand your knowledge base
                      </p>
                    </div>
                  </Link>

                  <Link
                    href="/chat"
                    className="flex items-center gap-3 rounded-xl border border-gray-200 p-4 transition hover:border-[#7165E8] hover:bg-[#7165E8]/5"
                  >
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-50 text-[#7165E8]">
                      <MessageSquare size={20} />
                    </div>

                    <div>
                      <p className="text-sm font-semibold">
                        Ask a question
                      </p>
                      <p className="mt-1 text-xs text-gray-500">
                        Search your documents with AI
                      </p>
                    </div>
                  </Link>

                  <Link
                    href="/documents"
                    className="flex items-center gap-3 rounded-xl border border-gray-200 p-4 transition hover:border-[#7165E8] hover:bg-[#7165E8]/5"
                  >
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-50 text-[#7165E8]">
                      <Files size={20} />
                    </div>

                    <div>
                      <p className="text-sm font-semibold">
                        Manage documents
                      </p>
                      <p className="mt-1 text-xs text-gray-500">
                        View or delete uploaded files
                      </p>
                    </div>
                  </Link>
                </div>
              </section>
            </div>

            {/* Footer */}
            <footer className="border-t border-gray-200 pt-5 text-center text-xs text-gray-400">
              Knowly · AI-powered document intelligence
            </footer>
          </div>
        </main>
      </div>
    </div>
  );
}
