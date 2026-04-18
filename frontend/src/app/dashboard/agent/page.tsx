"use client";
import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { agentApi } from "@/lib/api";
import { Zap, ZapOff, Save } from "lucide-react";

type AgentForm = {
  niche: string;
  sub_niche: string;
  audience_description: string;
  tone: string;
  posting_mode: string;
  reply_mode: string;
  cadence_minutes: number;
  emojis_allowed: boolean;
  banned_phrases: string;
  autonomy_level: string;
};

const TONES = [
  { value: "direct_insightful", label: "Direct & Insightful" },
  { value: "contrarian", label: "Contrarian / Provocative" },
  { value: "helpful_builder", label: "Helpful Builder / Educator" },
  { value: "witty_casual", label: "Witty & Casual" },
  { value: "analytical", label: "Analytical & Data-Driven" },
];

const MODES = [
  { value: "draft_only", label: "Draft Only (Manual Approval)" },
  { value: "auto_post_manual_reply", label: "Auto-Post, Manual Replies" },
  { value: "full_auto", label: "Full Autonomous" },
];

export default function AgentSetupPage() {
  const { register, handleSubmit, reset } = useForm<AgentForm>();
  const [saving, setSaving] = useState(false);
  const [isActive, setIsActive] = useState(false);
  const [toggling, setToggling] = useState(false);
  const [saved, setSaved] = useState(false);
  const [fetchError, setFetchError] = useState(false);

  useEffect(() => {
    agentApi.getProfile()
      .then((r) => {
        reset(r.data);
        setIsActive(r.data.is_active);
      })
      .catch(() => setFetchError(true));
  }, [reset]);

  const onSubmit = async (data: AgentForm) => {
    setSaving(true);
    setSaved(false);
    try {
      await agentApi.saveProfile(data);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } finally {
      setSaving(false);
    }
  };

  const handleToggle = async () => {
    setToggling(true);
    try {
      await agentApi.toggle(!isActive);
      setIsActive((v) => !v);
    } finally {
      setToggling(false);
    }
  };

  return (
    <div>
      <div className="flex items-start justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Agent Setup</h1>
          <p className="text-sm text-gray-500 mt-0.5">Configure how your agent thinks, writes, and posts</p>
        </div>
        <button
          onClick={handleToggle}
          disabled={toggling}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors border ${
            isActive
              ? "bg-green-50 text-green-700 border-green-200 hover:bg-green-100"
              : "bg-gray-50 text-gray-600 border-gray-200 hover:bg-gray-100"
          }`}
        >
          {isActive ? (
            <><Zap className="w-4 h-4" /> Agent Active</>
          ) : (
            <><ZapOff className="w-4 h-4" /> Agent Inactive</>
          )}
        </button>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Niche */}
        <div className="card p-6">
          <h2 className="font-semibold text-gray-900 mb-4">Niche Definition</h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Primary Niche *</label>
              <input
                {...register("niche", { required: true })}
                className="input"
                placeholder="e.g. AI Startups"
              />
            </div>
            <div>
              <label className="label">Sub-Niche</label>
              <input
                {...register("sub_niche")}
                className="input"
                placeholder="e.g. Bootstrapped SaaS"
              />
            </div>
          </div>
          <div className="mt-4">
            <label className="label">Target Audience</label>
            <textarea
              {...register("audience_description")}
              className="input"
              rows={2}
              placeholder="Founders, indie hackers, early-stage operators who build without VC..."
            />
          </div>
        </div>

        {/* Voice & Mode */}
        <div className="card p-6">
          <h2 className="font-semibold text-gray-900 mb-4">Voice & Behavior</h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Writing Tone</label>
              <select {...register("tone")} className="input">
                {TONES.map((t) => (
                  <option key={t.value} value={t.value}>{t.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Posting Mode</label>
              <select {...register("posting_mode")} className="input">
                {MODES.map((m) => (
                  <option key={m.value} value={m.value}>{m.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Reply Mode</label>
              <select {...register("reply_mode")} className="input">
                {MODES.map((m) => (
                  <option key={m.value} value={m.value}>{m.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Post Frequency (minutes between posts)</label>
              <input
                {...register("cadence_minutes", { valueAsNumber: true })}
                type="number"
                className="input"
                min={60}
                max={1440}
                placeholder="120"
              />
            </div>
          </div>
        </div>

        {/* Safety */}
        <div className="card p-6">
          <h2 className="font-semibold text-gray-900 mb-4">Safety & Guardrails</h2>
          <div>
            <label className="label">Banned Phrases (comma-separated)</label>
            <input
              {...register("banned_phrases")}
              className="input"
              placeholder="Game-changer, Revolutionary, Let's dive in, Unlock your potential"
            />
            <p className="text-xs text-gray-400 mt-1">
              The agent will never use these phrases in any generated content.
            </p>
          </div>
          <div className="mt-4 flex items-center gap-3">
            <input
              type="checkbox"
              {...register("emojis_allowed")}
              id="emojis"
              className="w-4 h-4 text-brand-600 border-gray-300 rounded"
            />
            <label htmlFor="emojis" className="text-sm text-gray-700">
              Allow emojis in generated content
            </label>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <button type="submit" disabled={saving} className="btn-primary gap-2">
            <Save className="w-4 h-4" />
            {saving ? "Saving..." : "Save Configuration"}
          </button>
          {saved && (
            <span className="text-sm text-green-600 font-medium">
              ✓ Saved successfully
            </span>
          )}
        </div>
      </form>
    </div>
  );
}
