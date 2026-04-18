"use client";
import { useState, useEffect } from "react";
import { xApi } from "@/lib/api";
import { useSearchParams } from "next/navigation";
import { CheckCircle2, Link2, Link2Off, ExternalLink } from "lucide-react";
import { Suspense } from "react";

function SettingsContent() {
  const [connected, setConnected] = useState(false);
  const [username, setUsername] = useState("");
  const [loading, setLoading] = useState(true);
  const [connecting, setConnecting] = useState(false);
  const [disconnecting, setDisconnecting] = useState(false);
  const searchParams = useSearchParams();

  useEffect(() => {
    xApi.getStatus()
      .then((r) => {
        setConnected(r.data.connected);
        setUsername(r.data.username || "");
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  // Show success banner if redirected back from X OAuth
  const connectionSuccess = searchParams.get("connection") === "success";
  const oauthUsername = searchParams.get("username");

  useEffect(() => {
    if (connectionSuccess) {
      setConnected(true);
      setUsername(oauthUsername || "");
    }
  }, [connectionSuccess, oauthUsername]);

  const handleConnect = async () => {
    setConnecting(true);
    try {
      const r = await xApi.getAuthUrl();
      window.location.href = r.data.url;
    } catch {
      setConnecting(false);
    }
  };

  const handleDisconnect = async () => {
    setDisconnecting(true);
    try {
      await xApi.disconnect();
      setConnected(false);
      setUsername("");
    } finally {
      setDisconnecting(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-sm text-gray-500 mt-0.5">Manage your X account connection</p>
      </div>

      {connectionSuccess && (
        <div className="mb-6 flex items-center gap-3 px-4 py-3 bg-green-50 border border-green-200 rounded-lg text-green-700 text-sm">
          <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
          X account connected successfully{oauthUsername ? ` as @${oauthUsername}` : ""}.
        </div>
      )}

      <div className="card p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-xl bg-black flex items-center justify-center flex-shrink-0">
              <svg viewBox="0 0 24 24" className="w-5 h-5 fill-white">
                <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.746l7.73-8.835L1.254 2.25H8.08l4.261 5.635 5.9-5.635zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
              </svg>
            </div>
            <div>
              <h3 className="font-semibold text-gray-900 text-sm">X (Twitter) Account</h3>
              {loading ? (
                <p className="text-xs text-gray-400 mt-0.5">Checking connection...</p>
              ) : connected ? (
                <p className="text-xs text-green-600 font-medium mt-0.5">
                  Connected {username ? `as @${username}` : ""}
                </p>
              ) : (
                <p className="text-xs text-gray-500 mt-0.5">
                  Not connected. Connect to allow the agent to post.
                </p>
              )}
            </div>
          </div>

          {!loading && (
            connected ? (
              <button
                onClick={handleDisconnect}
                disabled={disconnecting}
                className="btn-danger gap-2"
              >
                <Link2Off className="w-4 h-4" />
                {disconnecting ? "Disconnecting..." : "Disconnect"}
              </button>
            ) : (
              <button
                onClick={handleConnect}
                disabled={connecting}
                className="btn-primary gap-2"
              >
                <Link2 className="w-4 h-4" />
                {connecting ? "Redirecting..." : "Connect X Account"}
              </button>
            )
          )}
        </div>
      </div>

      {/* API Keys Guide */}
      <div className="card p-6 mt-4">
        <h3 className="font-semibold text-gray-900 text-sm mb-3">Where to get your API keys</h3>
        <div className="space-y-3 text-sm text-gray-600">
          <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
            <span className="font-bold text-gray-500 w-5 flex-shrink-0">1</span>
            <div>
              <span className="font-medium text-gray-800">X Developer Portal</span>
              <span className="text-gray-500"> — X_CLIENT_ID &amp; X_CLIENT_SECRET</span>
              <a
                href="https://developer.x.com"
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1 text-brand-600 text-xs mt-1 hover:underline"
              >
                developer.x.com <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>
          <div className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
            <span className="font-bold text-gray-500 w-5 flex-shrink-0">2</span>
            <div>
              <span className="font-medium text-gray-800">Google AI Studio</span>
              <span className="text-gray-500"> — GEMINI_API_KEY</span>
              <a
                href="https://aistudio.google.com/apikey"
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1 text-brand-600 text-xs mt-1 hover:underline"
              >
                aistudio.google.com/apikey <ExternalLink className="w-3 h-3" />
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function SettingsPage() {
  return (
    <Suspense fallback={<div className="p-8 text-gray-400">Loading settings...</div>}>
      <SettingsContent />
    </Suspense>
  );
}
