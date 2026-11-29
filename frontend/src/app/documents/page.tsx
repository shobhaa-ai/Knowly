
"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  FileText,
  Upload,
  Trash2,
  RefreshCw,
  ArrowLeft,
  MessageSquare,
} from "lucide-react";

import API_BASE_URL from "@/lib/api";

type Document = {
  id: string;
  filename: string;
  file_type: string;
  status: string;
  created_at: string;
};

type DocumentListResponse = {
  total: number;
  documents: Document[];
};

type UploadResponse = {
  status: string;
  document_id: string;
  filename: string;
  file_type: string | null;
  sections_extracted: number | null;
  message: string;
};

async function getErrorMessage(response: Response): Promise<string> {
  try {
    const data = await response.json();
    return data.detail || "Something went wrong.";
  } catch {
    return "Something went wrong. Please try again.";
  }
}

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadDocuments = useCallback(async () => {
    try {
      setError("");

      const response = await fetch(`${API_BASE_URL}/documents`);

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const data: DocumentListResponse = await response.json();
      setDocuments(data.documents);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load documents."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  async function handleUpload(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!selectedFile) {
      setError("Please select a file first.");
      return;
    }

    try {
      setUploading(true);
      setError("");
      setMessage("");

      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(`${API_BASE_URL}/documents`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      const data: UploadResponse = await response.json();

      setMessage(data.message);
      setSelectedFile(null);

      // Refresh the document list after a successful upload.
      await loadDocuments();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Document upload failed."
      );
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(documentId: string) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this document?"
    );

    if (!confirmed) return;

    try {
      setError("");
      setMessage("");

      const response = await fetch(
        `${API_BASE_URL}/documents/${documentId}`,
        { method: "DELETE" }
      );

      if (!response.ok) {
        throw new Error(await getErrorMessage(response));
      }

      setMessage("Document deleted successfully.");
      await loadDocuments();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Document deletion failed."
      );
    }
  }

  function formatDate(date: string) {
    return new Date(date).toLocaleDateString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  }

  function statusColor(status: string) {
    switch (status.toLowerCase()) {
      case "embedded":
        return "bg-green-100 text-green-700";
      case "processed":
        return "bg-blue-100 text-blue-700";
      case "failed":
        return "bg-red-100 text-red-700";
      default:
        return "bg-gray-100 text-gray-700";
    }
  }

  return (
    <main className="min-h-screen bg-[#F7F8FC] px-6 py-8 md:px-10">
      <div className="mx-auto max-w-6xl">

        <header className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <Link
              href="/"
              className="mb-3 inline-flex items-center gap-2 text-sm text-gray-500 hover:text-[#7165E8]"
            >
              <ArrowLeft size={16} />
              Back to Dashboard
            </Link>

            <h1 className="text-3xl font-bold text-[#191B2E]">
              Documents
            </h1>

            <p className="mt-2 text-gray-500">
              Upload and manage the knowledge base for Knowly.
            </p>
          </div>

          <Link
            href="/chat"
            className="inline-flex items-center gap-2 rounded-xl bg-[#7165E8] px-5 py-3 text-sm font-medium text-white hover:bg-[#6054D5]"
          >
            <MessageSquare size={17} />
            Open Chat
          </Link>
        </header>

        {/* Upload section */}
        <section className="mb-8 rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div className="mb-5 flex items-center gap-3">
            <div className="rounded-xl bg-purple-100 p-3 text-[#7165E8]">
              <Upload size={22} />
            </div>

            <div>
              <h2 className="font-semibold text-[#191B2E]">
                Upload a document
              </h2>
              <p className="text-sm text-gray-500">
                PDF, Markdown, TXT or HTML · Maximum 20 MB
              </p>
            </div>
          </div>

          <form onSubmit={handleUpload}>
            <div className="flex flex-col gap-4 sm:flex-row">
              <input
                type="file"
                accept=".pdf,.md,.txt,.html"
                onChange={(event) =>
                  setSelectedFile(event.target.files?.[0] || null)
                }
                className="block w-full rounded-xl border border-gray-200 p-3 text-sm text-gray-600 file:mr-4 file:rounded-lg file:border-0 file:bg-purple-50 file:px-4 file:py-2 file:font-medium file:text-[#7165E8]"
              />

              <button
                type="submit"
                disabled={!selectedFile || uploading}
                className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-[#7165E8] px-6 py-3 font-medium text-white hover:bg-[#6054D5] disabled:cursor-not-allowed disabled:opacity-50"
              >
                <Upload size={17} />
                {uploading ? "Uploading..." : "Upload"}
              </button>
            </div>
          </form>
        </section>

        {/* Feedback messages */}
        {error && (
          <div className="mb-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {message && (
          <div className="mb-5 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-700">
            {message}
          </div>
        )}

        {/* Document list */}
        <section className="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
          <div className="flex items-center justify-between border-b border-gray-100 p-6">
            <div>
              <h2 className="font-semibold text-[#191B2E]">
                Your knowledge base
              </h2>
              <p className="mt-1 text-sm text-gray-500">
                {documents.length} documents currently displayed
              </p>
            </div>

            <button
              onClick={loadDocuments}
              className="rounded-lg p-2 text-gray-500 hover:bg-gray-100"
              title="Refresh documents"
            >
              <RefreshCw size={18} />
            </button>
          </div>

          {loading ? (
            <div className="p-12 text-center text-gray-500">
              Loading documents...
            </div>
          ) : documents.length === 0 ? (
            <div className="p-12 text-center">
              <FileText
                size={40}
                className="mx-auto mb-4 text-gray-300"
              />
              <h3 className="font-medium text-[#191B2E]">
                No documents yet
              </h3>
              <p className="mt-2 text-sm text-gray-500">
                Upload your first document to build Knowly&apos;s knowledge base.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-gray-100">
              {documents.map((document) => (
                <div
                  key={document.id}
                  className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center"
                >
                  <div className="flex min-w-0 items-center gap-4">
                    <div className="rounded-xl bg-purple-50 p-3 text-[#7165E8]">
                      <FileText size={22} />
                    </div>

                    <div className="min-w-0">
                      <p className="truncate font-medium text-[#191B2E]">
                        {document.filename}
                      </p>
                      <p className="mt-1 text-xs text-gray-500">
                        {document.file_type.toUpperCase()} ·{" "}
                        {formatDate(document.created_at)}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-4 sm:justify-end">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-medium ${statusColor(document.status)}`}
                    >
                      {document.status}
                    </span>

                    <button
                      onClick={() => handleDelete(document.id)}
                      className="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-600"
                      title="Delete document"
                    >
                      <Trash2 size={18} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

      </div>
    </main>
  );
}
