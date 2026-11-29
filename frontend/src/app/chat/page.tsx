
"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  Bot,
  Send,
  User,
  FileText,
  Plus,
  Loader2,
  ChevronDown,
} from "lucide-react";

import API_BASE_URL from "@/lib/api";

type Source = {
  source: string | null;
  document_id: string | null;
  chunk_index: number | null;
  section_heading: string | null;
  page_number: number | null;
  content: string;
  distance: number;
  rerank_score: number | null;
};

type QueryResponse = {
  answer: string;
  sources: Source[];
  has_context: boolean;
};

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  hasContext?: boolean;
};

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (trimmedQuestion.length < 3 || loading) return;

    if (trimmedQuestion.length > 2000) {
      setError("Your question cannot exceed 2000 characters.");
      return;
    }

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: trimmedQuestion,
    };

    setMessages((previous) => [...previous, userMessage]);
    setQuestion("");
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/query`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: trimmedQuestion,
        }),
      });

      if (!response.ok) {
        let errorMessage = "Unable to get an answer from Knowly.";

        try {
          const data = await response.json();
          errorMessage = data.detail || errorMessage;
        } catch {
          // Keep the default error message.
        }

        throw new Error(errorMessage);
      }

      const data: QueryResponse = await response.json();

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: data.answer,
        sources: data.sources,
        hasContext: data.has_context,
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  function startNewChat() {
    if (loading) return;

    setMessages([]);
    setQuestion("");
    setError("");
  }

  return (
    <main className="flex min-h-screen flex-col bg-[#F7F8FC]">
      {/* Header */}
      <header className="flex items-center justify-between border-b border-gray-200 bg-white px-5 py-4 md:px-10">
        <div>
          <Link
            href="/"
            className="mb-2 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-[#7165E8]"
          >
            <ArrowLeft size={15} />
            Dashboard
          </Link>

          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-purple-100 p-2 text-[#7165E8]">
              <Bot size={23} />
            </div>

            <div>
              <h1 className="font-bold text-[#191B2E]">Knowly AI</h1>
              <p className="text-xs text-gray-500">
                Your document knowledge assistant
              </p>
            </div>
          </div>
        </div>

        <button
          onClick={startNewChat}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-xl border border-gray-200 px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-50 disabled:opacity-50"
        >
          <Plus size={17} />
          <span className="hidden sm:inline">New chat</span>
        </button>
      </header>

      {/* Chat area */}
      <section className="mx-auto flex w-full max-w-4xl flex-1 flex-col px-4 py-8 md:px-8">
        {messages.length === 0 ? (
          <div className="flex flex-1 flex-col items-center justify-center py-16 text-center">
            <div className="mb-5 rounded-2xl bg-purple-100 p-5 text-[#7165E8]">
              <Bot size={40} />
            </div>

            <h2 className="text-2xl font-bold text-[#191B2E]">
              Ask your documents anything.
            </h2>

            <p className="mt-3 max-w-md text-sm leading-6 text-gray-500">
              Knowly searches your uploaded documents, retrieves relevant
              information and generates answers grounded in your knowledge
              base.
            </p>

            <div className="mt-8 grid w-full max-w-xl gap-3 sm:grid-cols-2">
              {[
                "How many annual leave days are employees entitled to?",
                "Explain the leave approval process.",
                "What is the password update policy?",
                "What is the sick leave entitlement?",
              ].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => setQuestion(suggestion)}
                  className="rounded-xl border border-gray-200 bg-white p-4 text-left text-sm text-gray-600 transition hover:border-purple-300 hover:bg-purple-50"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="flex flex-1 flex-col gap-7">
            {messages.map((message) => (
              <div key={message.id}>
                <div
                  className={`flex gap-3 ${
                    message.role === "user" ? "flex-row-reverse" : ""
                  }`}
                >
                  <div
                    className={`h-9 w-9 shrink-0 rounded-xl flex items-center justify-center ${
                      message.role === "user"
                        ? "bg-[#191B2E] text-white"
                        : "bg-purple-100 text-[#7165E8]"
                    }`}
                  >
                    {message.role === "user" ? (
                      <User size={18} />
                    ) : (
                      <Bot size={19} />
                    )}
                  </div>

                  <div
                    className={`max-w-[85%] rounded-2xl px-5 py-4 ${
                      message.role === "user"
                        ? "bg-[#7165E8] text-white"
                        : "border border-gray-100 bg-white text-[#191B2E] shadow-sm"
                    }`}
                  >
                    <p className="whitespace-pre-wrap text-sm leading-7">
                      {message.content}
                    </p>
                  </div>
                </div>

                {/* Sources */}
                {message.role === "assistant" && (
                  <div className="ml-12 mt-3">
                    {message.hasContext ? (
                      <p className="mb-3 text-xs font-medium text-green-700">
                        Answer generated with retrieved context
                      </p>
                    ) : (
                      <p className="mb-3 text-xs font-medium text-amber-700">
                        No relevant context was available for this answer.
                      </p>
                    )}

                    {message.sources && message.sources.length > 0 && (
                      <div className="space-y-2">
                        <p className="text-xs font-semibold uppercase tracking-wide text-gray-500">
                          Sources ({message.sources.length})
                        </p>

                        {message.sources.map((source, index) => (
                          <details
                            key={`${message.id}-${index}`}
                            className="group rounded-xl border border-gray-200 bg-white"
                          >
                            <summary className="flex cursor-pointer list-none items-center justify-between gap-3 p-4">
                              <div className="flex min-w-0 items-center gap-3">
                                <FileText
                                  size={18}
                                  className="shrink-0 text-[#7165E8]"
                                />

                                <div className="min-w-0">
                                  <p className="text-sm font-medium text-[#191B2E]">
                                    {source.source || `Source ${index + 1}`}
                                  </p>

                                  <p className="truncate text-xs text-gray-500">
                                    {source.section_heading ||
                                      `Chunk ${source.chunk_index ?? "N/A"}`}
                                    {source.page_number != null &&
                                      ` · Page ${source.page_number}`}
                                  </p>
                                </div>
                              </div>

                              <ChevronDown
                                size={17}
                                className="shrink-0 text-gray-400 transition group-open:rotate-180"
                              />
                            </summary>

                            <div className="border-t border-gray-100 px-4 py-4">
                              <p className="whitespace-pre-wrap text-sm leading-6 text-gray-600">
                                {source.content}
                              </p>

                              <div className="mt-3 flex flex-wrap gap-3 text-xs text-gray-400">
                                <span>
                                  Distance: {source.distance.toFixed(4)}
                                </span>

                                {source.rerank_score != null && (
                                  <span>
                                    Rerank score:{" "}
                                    {source.rerank_score.toFixed(4)}
                                  </span>
                                )}

                                {source.document_id && (
                                  <span>
                                    Document:{" "}
                                    {source.document_id.slice(0, 8)}...
                                  </span>
                                )}
                              </div>
                            </div>
                          </details>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="ml-12 flex items-center gap-3 text-sm text-gray-500">
                <Loader2 size={18} className="animate-spin text-[#7165E8]" />
                Knowly is searching your documents...
              </div>
            )}
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="mt-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Input */}
        <form
          onSubmit={handleSubmit}
          className="sticky bottom-0 mt-8 rounded-2xl border border-gray-200 bg-white p-3 shadow-sm"
        >
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask Knowly about your documents..."
            rows={2}
            maxLength={2000}
            disabled={loading}
            className="w-full resize-none border-0 bg-transparent p-2 text-sm text-[#191B2E] outline-none placeholder:text-gray-400 disabled:opacity-60"
          />

          <div className="flex items-center justify-between border-t border-gray-100 pt-3">
            <span className="text-xs text-gray-400">
              {question.length}/2000 characters
            </span>

            <button
              type="submit"
              disabled={question.trim().length < 3 || loading}
              className="inline-flex items-center gap-2 rounded-xl bg-[#7165E8] px-5 py-2.5 text-sm font-medium text-white hover:bg-[#6054D5] disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Thinking..." : "Ask Knowly"}
              <Send size={15} />
            </button>
          </div>
        </form>

        <p className="mt-3 text-center text-xs text-gray-400">
          Knowly answers using your uploaded documents. Always verify important information against the sources.
        </p>
      </section>
    </main>
  );
}
