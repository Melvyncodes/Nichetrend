"use client";
import { useState, useEffect } from "react";
import { topicsApi } from "@/lib/api";
import { TrendingUp, RefreshCw, Flame } from "lucide-react";

type Topic = {
  id: number;
  title_or_topic: string;
  raw_context: string;
  score: number;
  status: string;
  discovered_at: string;
};

export default function TrendsPage() {
  const [topics, setTopics] = useState<Topic[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetch = async () => {
    setLoading(true);
    try {
      const r = await topicsApi.list();
      setTopics(r.data);
    } finally {
      setLoading(false);
    }
  };

  const refresh = async () => {
    setRefreshing(true);
    await topicsApi.refresh();
    setTimeout(async () => {
      await fetch();
      setRefreshing(false);
    }, 4000);
  };

  useEffect(() => { fetch(); }, []);

  const scoreBg = (score: number) => {
    if (score >= 85) return "bg-green-50 text-green-700 border-green-200";
    if (score >= 65) return "bg-yellow-50 text-yellow-700 border-yellow-200";
    return "bg-gray-50 text-gray-600 border-gray-200";
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Niche Trends</h1>
          <p className="text-sm text-gray-500 mt-0.5">Topics your agent discovered in your niche</p>
        </div>
        <button onClick={refresh} disabled={refreshing} className="btn-secondary gap-2">
          <RefreshCw className={`w-4 h-4 ${refreshing ? "animate-spin" : ""}`} />
          {refreshing ? "Discovering..." : "Refresh Topics"}
        </button>
      </div>

      {loading ? (
        <div className="space-y-3">
          {[1,2,3,4].map(i => (
            <div key={i} className="card p-5 animate-pulse">
              <div className="flex justify-between">
                <div className="h-4 bg-gray-100 rounded w-2/5" />
                <div className="h-6 bg-gray-100 rounded w-16" />
              </div>
              <div className="h-3 bg-gray-100 rounded w-3/4 mt-3" />
            </div>
          ))}
        </div>
      ) : topics.length === 0 ? (
        <div className="card p-12 text-center">
          <TrendingUp className="w-10 h-10 text-gray-300 mx-auto mb-3" />
          <p className="font-medium text-gray-700">No topics discovered yet</p>
          <p className="text-sm text-gray-400 mt-1">Click "Refresh Topics" to scan your niche</p>
        </div>
      ) : (
        <div className="space-y-3">
          {topics.map((t) => (
            <div key={t.id} className="card p-5 flex items-start gap-4 hover:shadow-md transition-shadow">
              <div className="flex-shrink-0 w-10 h-10 bg-brand-50 rounded-lg flex items-center justify-center">
                <Flame className="w-5 h-5 text-brand-600" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-4">
                  <h3 className="font-semibold text-gray-900 text-sm leading-tight">{t.title_or_topic}</h3>
                  <span className={`flex-shrink-0 px-2.5 py-1 text-xs font-bold rounded-full border ${scoreBg(t.score)}`}>
                    {t.score.toFixed(0)}%
                  </span>
                </div>
                <p className="text-sm text-gray-500 mt-1 leading-relaxed">{t.raw_context}</p>
                <div className="flex items-center gap-3 mt-2">
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${t.status === "used" ? "bg-blue-50 text-blue-600" : t.status === "pending" ? "bg-yellow-50 text-yellow-600" : "bg-gray-50 text-gray-500"}`}>
                    {t.status}
                  </span>
                  <span className="text-xs text-gray-400">
                    {new Date(t.discovered_at).toLocaleString()}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
