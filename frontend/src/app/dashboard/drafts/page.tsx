"use client";
import { useState, useEffect } from "react";
import { draftsApi } from "@/lib/api";
import { FileText } from "lucide-react";

type Draft = {
  id: number;
  type: string;
  content: string;
  variant_label: string;
  quality_score: number;
  status: string;
  created_at: string;
};

const STATUS_TABS = ["draft", "published", "rejected"];

const statusStyle: Record<string, string> = {
  draft: "bg-yellow-50 text-yellow-700",
  published: "bg-green-50 text-green-700",
  rejected: "bg-red-50 text-red-600",
  approved: "bg-blue-50 text-blue-700",
};

export default function DraftsPage() {
  const [tab, setTab] = useState("published");
  const [drafts, setDrafts] = useState<Draft[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    draftsApi
      .list(tab)
      .then((r) => setDrafts(r.data))
      .catch(() => setDrafts([]))
      .finally(() => setLoading(false));
  }, [tab]);

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Draft History</h1>
        <p className="text-sm text-gray-500 mt-0.5">All content the agent has generated</p>
      </div>

      <div className="flex gap-2 mb-6">
        {STATUS_TABS.map((s) => (
          <button
            key={s}
            onClick={() => setTab(s)}
            className={`px-4 py-1.5 text-sm font-medium rounded-full capitalize transition-colors ${
              tab === s ? "bg-brand-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1,2,3].map(i=>(
            <div key={i} className="card p-5 animate-pulse">
              <div className="h-4 bg-gray-100 rounded w-1/3 mb-3"/>
              <div className="h-12 bg-gray-100 rounded"/>
            </div>
          ))}
        </div>
      ) : drafts.length === 0 ? (
        <div className="card p-12 text-center">
          <FileText className="w-10 h-10 text-gray-300 mx-auto mb-3" />
          <p className="font-medium text-gray-700 capitalize">No {tab} drafts</p>
        </div>
      ) : (
        <div className="space-y-3">
          {drafts.map((d) => (
            <div key={d.id} className="card p-5">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <span className={d.type === "post" ? "badge-post" : "badge-reply"}>{d.type}</span>
                  <span className={`px-2 py-0.5 text-xs font-medium rounded-full capitalize ${statusStyle[d.status] || "bg-gray-50 text-gray-600"}`}>
                    {d.status}
                  </span>
                </div>
                <span className="text-xs text-gray-400">
                  {new Date(d.created_at).toLocaleString()}
                </span>
              </div>
              <p className="text-gray-800 text-sm leading-relaxed">{d.content}</p>
              {d.variant_label && (
                <p className="text-xs text-gray-400 mt-2 capitalize">Style: {d.variant_label.replace(/_/g," ")} · Score: {d.quality_score}</p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
