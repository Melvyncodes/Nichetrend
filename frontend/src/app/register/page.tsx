"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import Link from "next/link";

type Form = { name: string; email: string; password: string };

export default function RegisterPage() {
  const { register, handleSubmit } = useForm<Form>();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const onSubmit = async (data: Form) => {
    setLoading(true);
    setError("");
    try {
      await authApi.register(data.name, data.email, data.password);
      router.push("/login?registered=1");
    } catch (e: any) {
      setError(e.response?.data?.detail || "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-brand-50 to-white px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-12 h-12 bg-brand-600 rounded-xl mb-4">
            <span className="text-white font-bold text-xl">N</span>
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Create your account</h1>
          <p className="text-gray-500 mt-1 text-sm">Start running your niche agent today</p>
        </div>

        <div className="card p-8">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label className="label">Full Name</label>
              <input {...register("name", { required: true })} className="input" placeholder="Melvin Atsiangbe" />
            </div>
            <div>
              <label className="label">Email</label>
              <input {...register("email", { required: true })} type="email" className="input" placeholder="you@example.com" />
            </div>
            <div>
              <label className="label">Password</label>
              <input {...register("password", { required: true })} type="password" className="input" placeholder="Min. 8 characters" />
            </div>

            {error && (
              <p className="text-sm text-red-600 bg-red-50 px-3 py-2 rounded-lg">{error}</p>
            )}

            <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
              {loading ? "Creating account..." : "Create Account"}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-6">
            Already have an account?{" "}
            <Link href="/login" className="text-brand-600 font-medium hover:underline">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
