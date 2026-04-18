"use client";
import { useState, useEffect, useCallback } from "react";
import { draftsApi } from "@/lib/api";
import { CheckCircle, XCircle, RefreshCw, Sparkles } from "lucide-react";

type Draft = {
  id: number;
  type: string;
  content: string;
  variant_label: string;
  quality_score: number;
  status: string;
  created_at: string;
};

export default function DashboardPage() {
  const [drafts, setDrafts] = useState<Draft[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [acting, setActing] = useState<number | null>(null);

  const fetchDrafts = useCallback(async () => {
    setLoading(true);
    try {
      const r = await draftsApi.list("draft");
      setDrafts(r.data);
    } catch {
      setDrafts([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchDrafts(); }, [fetchDrafts]);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      await draftsApi.generate();
      setTimeout(fetchDrafts, 3000); // Give background task time to run
    } finally {
      setGenerating(false);
    }
  };

  const handleAction = async (id: number, action: "approve" | "reject") => {
    setActing(id);
    try {
      if (action === "approve") await draftsApi.approve(id);
      else await draftsApi.reject(id);
      setDrafts((prev) => prev.filter((d) => d.id !== id));
    } finally {
      setActing(null);
    }
  };

  const scoreColor = (score: number) => {
    if (score >= 85) return "text-green-600";
    if (score >= 70) return "text-yellow-600";
    return "text-red-500";
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Pending Approvals</h1>
          <p className="text-sm text-gray-500 mt-0.5">Review and approve your agent's generated content</p>
        </div>
        <div className="flex gap-3">
          <button onClick={fetchDrafts} className="btn-secondary gap-2">
            <RefreshCw className="w-4 h-4" />
            Refresh
          </button>
          <button onClick={handleGenerate} disabled={generating} className="btn-primary gap-2">
            <Sparkles className="w-4 h-4" />
            {generating ? "Generating..." : "Generate Draft"}
          </button>
        </div>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2].map((i) => (
            <div key={i} className="card p-6 animate-pulse">
              <div className="h-4 bg-gray-100 rounded w-1/4 mb-4" />
              <div className="h-16 bg-gray-100 rounded mb-4" />
              <div className="flex gap-3">
                <div className="h-8 bg-gray-100 rounded w-28" />
                <div className="h-8 bg-gray-100 rounded w-28" />
              </div>
            </div>
          ))}
        </div>
      ) : drafts.length === 0 ? (
        <div className="card p-12 text-center">
          <Sparkles className="w-10 h-10 text-gray-300 mx-auto mb-3" />
          <p className="font-medium text-gray-700">No pending drafts right now</p>
          <p className="text-sm text-gray-400 mt-1">Click "Generate Draft" to create one, or wait for the agent to auto-generate.</p>
        </div>
      ) : (
        <div className="space-y-5">
          {drafts.map((draft) => (
            <div key={draft.id} className="card p-6">
              <div className="flex items-center justify-between mb-4">
                <span className={draft.type === "post" ? "badge-post" : "badge-reply"}>
                  {draft.type}
                </span>
                <div className="flex items-center gap-4 text-xs text-gray-400">
                  {draft.variant_label && (
                    <span className="capitalize">Style: {draft.variant_label.replace(/_/g, " ")}</span>
                  )}
                  <span>
                    Score:{" "}
                    <span className={`font-semibold ${scoreColor(draft.quality_score)}`}>
                      {draft.quality_score}
                    </span>
                  </span>
                </div>
              </div>

              <p className="text-gray-800 text-base leading-relaxed mb-5 bg-gray-50 px-4 py-3 rounded-lg border border-gray-100">
                {draft.content}
              </p>

              <div className="flex gap-3">
                <button
                  onClick={() => handleAction(draft.id, "approve")}
                  disabled={acting === draft.id}
                  className="btn-primary gap-2"
                >
                  <CheckCircle className="w-4 h-4" />
                  {acting === draft.id ? "Publishing..." : "Approve & Post"}
                </button>
                <button
                  onClick={() => handleAction(draft.id, "reject")}
                  disabled={acting === draft.id}
                  className="btn-danger gap-2"
                >
                  <XCircle className="w-4 h-4" />
                  Reject
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
