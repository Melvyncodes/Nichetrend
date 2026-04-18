"use client";
import { useState, useEffect } from "react";
import { logsApi } from "@/lib/api";
import { ScrollText, CheckCircle2, XCircle, AlertTriangle } from "lucide-react";

type Log = {
  id: number;
  action_type: string;
  payload: any;
  result: string;
  error_message: string | null;
  created_at: string;
};

const resultIcon = (result: string) => {
  if (result === "success") return <CheckCircle2 className="w-4 h-4 text-green-500 flex-shrink-0" />;
  if (result === "blocked") return <AlertTriangle className="w-4 h-4 text-yellow-500 flex-shrink-0" />;
  return <XCircle className="w-4 h-4 text-red-500 flex-shrink-0" />;
};

const actionLabel: Record<string, string> = {
  post_published: "Post Published",
  post_generated: "Post Generated",
  post_publish_failed: "Publish Failed",
  safety_block: "Safety Block",
  reply_sent: "Reply Sent",
};

export default function LogsPage() {
  const [logs, setLogs] = useState<Log[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    logsApi.list()
      .then((r) => setLogs(r.data))
      .catch(() => setLogs([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Activity Logs</h1>
        <p className="text-sm text-gray-500 mt-0.5">Everything your agent has done</p>
      </div>

      {loading ? (
        <div className="space-y-2">
          {[1,2,3,4,5].map(i => (
            <div key={i} className="card p-4 animate-pulse flex gap-3">
              <div className="w-4 h-4 bg-gray-100 rounded-full flex-shrink-0 mt-0.5" />
              <div className="flex-1">
                <div className="h-3 bg-gray-100 rounded w-1/3 mb-2" />
                <div className="h-3 bg-gray-100 rounded w-2/3" />
              </div>
            </div>
          ))}
        </div>
      ) : logs.length === 0 ? (
        <div className="card p-12 text-center">
          <ScrollText className="w-10 h-10 text-gray-300 mx-auto mb-3" />
          <p className="font-medium text-gray-700">No activity yet</p>
          <p className="text-sm text-gray-400 mt-1">Logs will appear once your agent starts running.</p>
        </div>
      ) : (
        <div className="card divide-y divide-gray-100">
          {logs.map((log) => (
            <div key={log.id} className="flex items-start gap-3 px-5 py-4">
              {resultIcon(log.result)}
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-medium text-gray-800">
                    {actionLabel[log.action_type] ?? log.action_type.replace(/_/g, " ")}
                  </span>
                  <span className="text-xs text-gray-400 flex-shrink-0">
                    {new Date(log.created_at).toLocaleString()}
                  </span>
                </div>
                {log.error_message && (
                  <p className="text-xs text-red-500 mt-0.5">{log.error_message}</p>
                )}
                {log.payload && (
                  <p className="text-xs text-gray-400 mt-0.5 truncate">
                    {JSON.stringify(log.payload)}
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
