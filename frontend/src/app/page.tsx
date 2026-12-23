"use client";

import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { z } from "zod";
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  ChevronDown,
  Info,
  Loader2,
  RotateCcw,
  Sparkles,
} from "lucide-react";

import {
  extractApiError,
  fetchEvaluation,
  fetchHealth,
  fetchModelInfo,
  predictChurn,
  type PredictionRequest,
} from "@/services/api";
import { EMPTY_CUSTOMER, SAMPLE_CUSTOMERS } from "@/data/samples";

const predictionSchema = z.object({
  gender: z.enum(["Male", "Female"]),
  SeniorCitizen: z.union([z.literal(0), z.literal(1)]),
  Partner: z.enum(["Yes", "No"]),
  Dependents: z.enum(["Yes", "No"]),
  tenure: z.coerce.number().int().min(0, "Tenure must be 0 or greater").max(120, "Max 120 months"),
  PhoneService: z.enum(["Yes", "No"]),
  MultipleLines: z.enum(["Yes", "No", "No phone service"]),
  InternetService: z.enum(["DSL", "Fiber optic", "No"]),
  OnlineSecurity: z.enum(["Yes", "No", "No internet service"]),
  OnlineBackup: z.enum(["Yes", "No", "No internet service"]),
  DeviceProtection: z.enum(["Yes", "No", "No internet service"]),
  TechSupport: z.enum(["Yes", "No", "No internet service"]),
  StreamingTV: z.enum(["Yes", "No", "No internet service"]),
  StreamingMovies: z.enum(["Yes", "No", "No internet service"]),
  Contract: z.enum(["Month-to-month", "One year", "Two year"]),
  PaperlessBilling: z.enum(["Yes", "No"]),
  PaymentMethod: z.enum([
    "Electronic check",
    "Mailed check",
    "Bank transfer (automatic)",
    "Credit card (automatic)",
  ]),
  MonthlyCharges: z.coerce.number().min(0, "Must be >= 0").max(1000, "Max $1,000"),
  TotalCharges: z.coerce.number().min(0, "Must be >= 0").max(100000, "Max $100,000"),
});

const inputClass =
  "w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 shadow-2xs transition focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-600/15";
const labelClass = "block text-xs font-medium text-slate-700 mb-1.5";

export default function HomePage() {
  const [formState, setFormState] = useState<PredictionRequest>(EMPTY_CUSTOMER);
  const [activePresetId, setActivePresetId] = useState<string | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);

  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: fetchHealth,
    retry: 1,
    staleTime: 30_000,
  });

  const modelInfoQuery = useQuery({
    queryKey: ["model-info"],
    queryFn: fetchModelInfo,
    retry: 1,
    staleTime: 60_000,
  });

  const evaluationQuery = useQuery({
    queryKey: ["evaluation"],
    queryFn: fetchEvaluation,
    retry: 1,
    staleTime: 60_000,
  });

  const predictionMutation = useMutation({
    mutationFn: predictChurn,
  });

  const handleLoadSample = (presetId: string) => {
    const preset = SAMPLE_CUSTOMERS.find((p) => p.id === presetId);
    if (!preset) return;
    setFormState({ ...preset.payload });
    setActivePresetId(preset.id);
    setValidationError(null);
    predictionMutation.reset();
  };

  const handleReset = () => {
    setFormState({ ...EMPTY_CUSTOMER });
    setActivePresetId(null);
    setValidationError(null);
    predictionMutation.reset();
  };

  const updateField = <K extends keyof PredictionRequest>(
    key: K,
    value: PredictionRequest[K]
  ) => {
    setFormState((prev) => ({ ...prev, [key]: value }));
    setActivePresetId(null);
    setValidationError(null);
    predictionMutation.reset();
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = predictionSchema.safeParse(formState);
    if (!parsed.success) {
      const firstIssue = parsed.error.issues[0];
      setValidationError(
        `${firstIssue.path.join(".") || "Input"}: ${firstIssue.message}`
      );
      return;
    }
    setValidationError(null);
    predictionMutation.mutate(parsed.data);
  };

  const result = predictionMutation.data;
  const maxAbsImpact = result
    ? Math.max(...result.top_factors.map((f) => Math.abs(f.impact)), 0.01)
    : 1;

  return (
    <div className="min-h-screen bg-[#f5f7f8] text-slate-900">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-10 lg:py-12">
        {/* Header */}
        <header className="mb-8 flex flex-col gap-4 border-b border-slate-200 pb-6 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="mb-2 inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50 px-3 py-1 text-xs font-medium text-teal-800">
              <span>Telco Churn Classifier</span>
              <span className="text-teal-400">•</span>
              <span className="font-mono">SHAP Log-Odds Explainability</span>
            </div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
              Customer Retention Predictor
            </h1>
            <p className="mt-1.5 max-w-2xl text-sm text-slate-600">
              Load a customer profile or edit the 19 account attributes to inspect the model&apos;s
              churn score, decision cutoff, and grouped SHAP feature attributions.
            </p>
          </div>

          <div className="flex items-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-600 shadow-2xs sm:self-auto">
            <span
              className={`h-2 w-2 rounded-full ${
                healthQuery.data?.status === "healthy"
                  ? "bg-emerald-600"
                  : healthQuery.isLoading
                    ? "bg-slate-400"
                    : "bg-rose-500"
              }`}
            />
            <span>
              {healthQuery.data?.status === "healthy"
                ? `API Ready (${modelInfoQuery.data?.model_type ?? "Model details unavailable"})`
                : healthQuery.isLoading
                  ? "Checking API..."
                  : "API Unreachable"}
            </span>
          </div>
        </header>

        {/* Sample Loader Bar */}
        <section
          aria-label="Sample customer presets"
          className="mb-6 rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
        >
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                1. Load Sample Customer
              </h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Populate all 19 input fields with a benchmark profile, or adjust any field below.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              {SAMPLE_CUSTOMERS.map((preset) => {
                const isActive = activePresetId === preset.id;
                return (
                  <button
                    key={preset.id}
                    type="button"
                    onClick={() => handleLoadSample(preset.id)}
                    title={preset.summary}
                    className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                      isActive
                        ? "border-teal-700 bg-teal-700 text-white"
                        : "border-slate-200 bg-slate-50 text-slate-700 hover:border-teal-300 hover:bg-teal-50/60"
                    }`}
                  >
                    <Sparkles className="h-3.5 w-3.5" />
                    {preset.label}
                  </button>
                );
              })}
              <button
                type="button"
                onClick={handleReset}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-50"
              >
                <RotateCcw className="h-3.5 w-3.5" />
                Reset
              </button>
            </div>
          </div>
        </section>

        {/* Main 2-Column Workspace */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-start">
          {/* Left: Customer Form */}
          <form
            onSubmit={handleSubmit}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs sm:p-6 lg:col-span-6"
          >
            <div className="mb-5 flex items-center justify-between border-b border-slate-100 pb-4">
              <div>
                <h2 className="text-base font-semibold text-slate-900">
                  2. Customer Attributes (19 Features)
                </h2>
                <p className="text-xs text-slate-500">
                  Primary contract, billing, and security drivers shown first.
                </p>
              </div>
            </div>

            {/* Key Inputs First */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="Contract" className={labelClass}>
                  Contract
                </label>
                <select
                  id="Contract"
                  value={formState.Contract}
                  onChange={(e) =>
                    updateField("Contract", e.target.value as PredictionRequest["Contract"])
                  }
                  className={inputClass}
                >
                  <option value="Month-to-month">Month-to-month</option>
                  <option value="One year">One year</option>
                  <option value="Two year">Two year</option>
                </select>
              </div>

              <div>
                <label htmlFor="tenure" className={labelClass}>
                  Tenure (months)
                </label>
                <input
                  id="tenure"
                  type="number"
                  min={0}
                  max={120}
                  step={1}
                  value={formState.tenure}
                  onChange={(e) => updateField("tenure", Number(e.target.value))}
                  className={inputClass}
                />
              </div>

              <div>
                <label htmlFor="InternetService" className={labelClass}>
                  Internet Service
                </label>
                <select
                  id="InternetService"
                  value={formState.InternetService}
                  onChange={(e) =>
                    updateField(
                      "InternetService",
                      e.target.value as PredictionRequest["InternetService"]
                    )
                  }
                  className={inputClass}
                >
                  <option value="Fiber optic">Fiber optic</option>
                  <option value="DSL">DSL</option>
                  <option value="No">No</option>
                </select>
              </div>

              <div>
                <label htmlFor="PaymentMethod" className={labelClass}>
                  Payment Method
                </label>
                <select
                  id="PaymentMethod"
                  value={formState.PaymentMethod}
                  onChange={(e) =>
                    updateField(
                      "PaymentMethod",
                      e.target.value as PredictionRequest["PaymentMethod"]
                    )
                  }
                  className={inputClass}
                >
                  <option value="Electronic check">Electronic check</option>
                  <option value="Mailed check">Mailed check</option>
                  <option value="Bank transfer (automatic)">Bank transfer (automatic)</option>
                  <option value="Credit card (automatic)">Credit card (automatic)</option>
                </select>
              </div>

              <div>
                <label htmlFor="MonthlyCharges" className={labelClass}>
                  Monthly Charges ($)
                </label>
                <input
                  id="MonthlyCharges"
                  type="number"
                  min={0}
                  max={1000}
                  step="0.01"
                  value={formState.MonthlyCharges}
                  onChange={(e) => updateField("MonthlyCharges", Number(e.target.value))}
                  className={inputClass}
                />
              </div>

              <div>
                <label htmlFor="TotalCharges" className={labelClass}>
                  Total Charges ($)
                </label>
                <input
                  id="TotalCharges"
                  type="number"
                  min={0}
                  max={100000}
                  step="0.01"
                  value={formState.TotalCharges}
                  onChange={(e) => updateField("TotalCharges", Number(e.target.value))}
                  className={inputClass}
                />
              </div>

              <div>
                <label htmlFor="OnlineSecurity" className={labelClass}>
                  Online Security
                </label>
                <select
                  id="OnlineSecurity"
                  value={formState.OnlineSecurity}
                  onChange={(e) =>
                    updateField(
                      "OnlineSecurity",
                      e.target.value as PredictionRequest["OnlineSecurity"]
                    )
                  }
                  className={inputClass}
                >
                  <option value="No">No</option>
                  <option value="Yes">Yes</option>
                  <option value="No internet service">No internet service</option>
                </select>
              </div>

              <div>
                <label htmlFor="TechSupport" className={labelClass}>
                  Tech Support
                </label>
                <select
                  id="TechSupport"
                  value={formState.TechSupport}
                  onChange={(e) =>
                    updateField(
                      "TechSupport",
                      e.target.value as PredictionRequest["TechSupport"]
                    )
                  }
                  className={inputClass}
                >
                  <option value="No">No</option>
                  <option value="Yes">Yes</option>
                  <option value="No internet service">No internet service</option>
                </select>
              </div>
            </div>

            {/* Expandable Section 1: Demographics & Billing */}
            <details className="group mt-5 rounded-lg border border-slate-200 bg-slate-50/70">
              <summary className="flex cursor-pointer list-none items-center justify-between px-4 py-3 text-xs font-semibold text-slate-700 select-none">
                <span>Demographics & Billing Preferences (5 fields)</span>
                <ChevronDown className="h-4 w-4 text-slate-400 transition-transform group-open:rotate-180" />
              </summary>
              <div className="grid grid-cols-1 gap-4 border-t border-slate-200 bg-white p-4 sm:grid-cols-2 rounded-b-lg">
                <div>
                  <label htmlFor="gender" className={labelClass}>
                    Gender
                  </label>
                  <select
                    id="gender"
                    value={formState.gender}
                    onChange={(e) =>
                      updateField("gender", e.target.value as PredictionRequest["gender"])
                    }
                    className={inputClass}
                  >
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="SeniorCitizen" className={labelClass}>
                    Senior Citizen
                  </label>
                  <select
                    id="SeniorCitizen"
                    value={String(formState.SeniorCitizen)}
                    onChange={(e) =>
                      updateField("SeniorCitizen", Number(e.target.value) as 0 | 1)
                    }
                    className={inputClass}
                  >
                    <option value="0">No (0)</option>
                    <option value="1">Yes (1)</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="Partner" className={labelClass}>
                    Partner
                  </label>
                  <select
                    id="Partner"
                    value={formState.Partner}
                    onChange={(e) =>
                      updateField("Partner", e.target.value as PredictionRequest["Partner"])
                    }
                    className={inputClass}
                  >
                    <option value="Yes">Yes</option>
                    <option value="No">No</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="Dependents" className={labelClass}>
                    Dependents
                  </label>
                  <select
                    id="Dependents"
                    value={formState.Dependents}
                    onChange={(e) =>
                      updateField(
                        "Dependents",
                        e.target.value as PredictionRequest["Dependents"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="Yes">Yes</option>
                    <option value="No">No</option>
                  </select>
                </div>

                <div className="sm:col-span-2">
                  <label htmlFor="PaperlessBilling" className={labelClass}>
                    Paperless Billing
                  </label>
                  <select
                    id="PaperlessBilling"
                    value={formState.PaperlessBilling}
                    onChange={(e) =>
                      updateField(
                        "PaperlessBilling",
                        e.target.value as PredictionRequest["PaperlessBilling"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="Yes">Yes</option>
                    <option value="No">No</option>
                  </select>
                </div>
              </div>
            </details>

            {/* Expandable Section 2: Phone & Additional Add-ons */}
            <details className="group mt-3 rounded-lg border border-slate-200 bg-slate-50/70">
              <summary className="flex cursor-pointer list-none items-center justify-between px-4 py-3 text-xs font-semibold text-slate-700 select-none">
                <span>Phone & Additional Add-on Services (6 fields)</span>
                <ChevronDown className="h-4 w-4 text-slate-400 transition-transform group-open:rotate-180" />
              </summary>
              <div className="grid grid-cols-1 gap-4 border-t border-slate-200 bg-white p-4 sm:grid-cols-2 rounded-b-lg">
                <div>
                  <label htmlFor="PhoneService" className={labelClass}>
                    Phone Service
                  </label>
                  <select
                    id="PhoneService"
                    value={formState.PhoneService}
                    onChange={(e) =>
                      updateField(
                        "PhoneService",
                        e.target.value as PredictionRequest["PhoneService"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="Yes">Yes</option>
                    <option value="No">No</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="MultipleLines" className={labelClass}>
                    Multiple Lines
                  </label>
                  <select
                    id="MultipleLines"
                    value={formState.MultipleLines}
                    onChange={(e) =>
                      updateField(
                        "MultipleLines",
                        e.target.value as PredictionRequest["MultipleLines"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="No">No</option>
                    <option value="Yes">Yes</option>
                    <option value="No phone service">No phone service</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="OnlineBackup" className={labelClass}>
                    Online Backup
                  </label>
                  <select
                    id="OnlineBackup"
                    value={formState.OnlineBackup}
                    onChange={(e) =>
                      updateField(
                        "OnlineBackup",
                        e.target.value as PredictionRequest["OnlineBackup"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="No">No</option>
                    <option value="Yes">Yes</option>
                    <option value="No internet service">No internet service</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="DeviceProtection" className={labelClass}>
                    Device Protection
                  </label>
                  <select
                    id="DeviceProtection"
                    value={formState.DeviceProtection}
                    onChange={(e) =>
                      updateField(
                        "DeviceProtection",
                        e.target.value as PredictionRequest["DeviceProtection"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="No">No</option>
                    <option value="Yes">Yes</option>
                    <option value="No internet service">No internet service</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="StreamingTV" className={labelClass}>
                    Streaming TV
                  </label>
                  <select
                    id="StreamingTV"
                    value={formState.StreamingTV}
                    onChange={(e) =>
                      updateField(
                        "StreamingTV",
                        e.target.value as PredictionRequest["StreamingTV"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="No">No</option>
                    <option value="Yes">Yes</option>
                    <option value="No internet service">No internet service</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="StreamingMovies" className={labelClass}>
                    Streaming Movies
                  </label>
                  <select
                    id="StreamingMovies"
                    value={formState.StreamingMovies}
                    onChange={(e) =>
                      updateField(
                        "StreamingMovies",
                        e.target.value as PredictionRequest["StreamingMovies"]
                      )
                    }
                    className={inputClass}
                  >
                    <option value="No">No</option>
                    <option value="Yes">Yes</option>
                    <option value="No internet service">No internet service</option>
                  </select>
                </div>
              </div>
            </details>

            {validationError && (
              <div
                role="alert"
                className="mt-4 flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs text-rose-800"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{validationError}</span>
              </div>
            )}

            <div className="mt-6">
              <button
                type="submit"
                disabled={predictionMutation.isPending}
                className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-teal-700 px-4 py-2.5 text-sm font-semibold text-white shadow-2xs transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {predictionMutation.isPending ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Running Prediction...
                  </>
                ) : (
                  <>
                    Predict Churn
                    <ArrowRight className="h-4 w-4" />
                  </>
                )}
              </button>
            </div>
          </form>

          {/* Right: Prediction & SHAP Explanation */}
          <section
            aria-label="Prediction output and SHAP explanation"
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs sm:p-6 lg:col-span-6"
          >
            <div className="mb-5 border-b border-slate-100 pb-4">
              <h2 className="text-base font-semibold text-slate-900">
                3. Prediction & Feature Attribution
              </h2>
              <p className="text-xs text-slate-500">
                Live output from the trained Gradient Boosting pipeline and SHAP TreeExplainer.
              </p>
            </div>

            {predictionMutation.isError && (
              <div
                role="alert"
                className="mb-4 flex items-start gap-2.5 rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-900"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
                <div>
                  <p className="font-medium">Prediction request failed</p>
                  <p className="mt-0.5 text-xs text-rose-700">
                    {extractApiError(predictionMutation.error)}
                  </p>
                </div>
              </div>
            )}

            {!result && !predictionMutation.isPending && (
              <div className="flex min-h-[340px] flex-col items-center justify-center rounded-lg border border-dashed border-slate-200 bg-slate-50/60 px-6 py-12 text-center">
                <div className="mb-3 rounded-full border border-slate-200 bg-white p-3 text-teal-700 shadow-2xs">
                  <Info className="h-5 w-5" />
                </div>
                <h3 className="text-sm font-semibold text-slate-800">
                  No prediction generated yet
                </h3>
                <p className="mt-1.5 max-w-sm text-xs leading-relaxed text-slate-500">
                  Select a sample customer preset above or enter account attributes on the left,
                  then click <span className="font-medium text-slate-700">Predict Churn</span> to
                  inspect the model probability and feature contributions.
                </p>
              </div>
            )}

            {predictionMutation.isPending && (
              <div className="flex min-h-[340px] flex-col items-center justify-center gap-3 rounded-lg border border-slate-200 bg-slate-50/50 py-12">
                <Loader2 className="h-6 w-6 animate-spin text-teal-700" />
                <p className="text-xs font-medium text-slate-600">
                  Running preprocessing pipeline and SHAP attribution...
                </p>
              </div>
            )}

            {result && !predictionMutation.isPending && (
              <div className="space-y-6">
                {/* Summary KPI Row */}
                <div className="grid grid-cols-1 gap-4 rounded-xl border border-slate-200 bg-slate-50/70 p-4 sm:grid-cols-3">
                  <div>
                    <div className="text-xs font-medium text-slate-500">Churn Probability</div>
                    <div className="mt-1 font-mono text-3xl font-semibold tracking-tight text-slate-900">
                      {(result.probability * 100).toFixed(1)}%
                    </div>
                    <div className="mt-0.5 font-mono text-[11px] text-slate-500">
                      raw: {result.probability.toFixed(6)}
                    </div>
                  </div>

                  <div>
                    <div className="text-xs font-medium text-slate-500">Classification</div>
                    <div className="mt-2">
                      <span
                        className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${
                          result.predicted_class === "Churn"
                            ? "border border-rose-200 bg-rose-50 text-rose-800"
                            : "border border-emerald-200 bg-emerald-50 text-emerald-800"
                        }`}
                      >
                        {result.predicted_class === "Churn" ? (
                          <AlertCircle className="h-3.5 w-3.5" />
                        ) : (
                          <CheckCircle2 className="h-3.5 w-3.5" />
                        )}
                        {result.predicted_class}
                      </span>
                    </div>
                  </div>

                  <div>
                    <div className="text-xs font-medium text-slate-500">Decision Cutoff</div>
                    <div className="mt-1 font-mono text-xl font-semibold text-slate-800">
                      {(result.threshold * 100).toFixed(1)}%
                    </div>
                    <div className="mt-0.5 font-mono text-[11px] text-slate-500">
                      cutoff: {result.threshold.toFixed(4)}
                    </div>
                  </div>
                </div>

                {/* Probability Bar with Cutoff Marker */}
                <div>
                  <div className="mb-1.5 flex items-center justify-between text-xs text-slate-600">
                    <span>0% (Retained)</span>
                    <span className="font-mono text-[11px] text-slate-500">
                      Cutoff at {(result.threshold * 100).toFixed(1)}%
                    </span>
                    <span>100% (Churn)</span>
                  </div>
                  <div className="relative h-3.5 w-full overflow-hidden rounded-full bg-slate-200">
                    <div
                      className={`h-full rounded-full transition-all duration-300 ${
                        result.predicted_class === "Churn" ? "bg-rose-600" : "bg-emerald-600"
                      }`}
                      style={{ width: `${Math.min(100, Math.max(0, result.probability * 100))}%` }}
                    />
                    <div
                      aria-label="Classification threshold marker"
                      className="absolute top-0 bottom-0 w-0.5 bg-slate-900"
                      style={{ left: `${result.threshold * 100}%` }}
                      title={`Classification threshold: ${(result.threshold * 100).toFixed(1)}%`}
                    />
                  </div>
                </div>

                {/* Grouped SHAP Factors */}
                <div>
                  <div className="mb-3 flex flex-col gap-1 sm:flex-row sm:items-baseline sm:justify-between">
                    <h3 className="text-sm font-semibold text-slate-900">
                      Top Grouped Feature Contributions
                    </h3>
                    <span className="font-mono text-[11px] text-slate-500">
                      Unit: log-odds (base {result.base_value.toFixed(3)})
                    </span>
                  </div>

                  <div className="space-y-2.5">
                    {result.top_factors.map((factor) => {
                      const pct = (Math.abs(factor.impact) / maxAbsImpact) * 100;
                      const isPositive = factor.impact >= 0;
                      return (
                        <div
                          key={factor.feature}
                          className="rounded-lg border border-slate-200/80 bg-slate-50/50 px-3.5 py-2.5"
                        >
                          <div className="flex items-center justify-between gap-2 text-xs">
                            <div className="min-w-0">
                              <span className="font-semibold text-slate-800">
                                {factor.feature}
                              </span>
                              <span className="mx-1.5 text-slate-300">•</span>
                              <span className="text-slate-600">{factor.value}</span>
                              {factor.constituent_count > 1 && (
                                <span className="ml-1.5 text-[11px] text-slate-400">
                                  ({factor.constituent_count} encoded signals)
                                </span>
                              )}
                            </div>
                            <span
                              className={`shrink-0 font-mono font-semibold ${
                                isPositive ? "text-rose-700" : "text-emerald-700"
                              }`}
                            >
                              {isPositive ? "+" : ""}
                              {factor.impact.toFixed(3)} log-odds
                            </span>
                          </div>

                          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-slate-200">
                            <div
                              className={`h-full rounded-full ${
                                isPositive ? "bg-rose-500" : "bg-emerald-600"
                              }`}
                              style={{ width: `${Math.max(4, pct)}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
                    Values above are additive SHAP <strong className="font-medium">log-odds</strong>{" "}
                    contributions (not probability percentage points). Positive log-odds move this
                    account&apos;s score upward relative to the training baseline (
                    {result.base_value.toFixed(3)}); negative values move it downward. Feature
                    associations do not establish causation.
                  </p>
                </div>

                {/* Cautious Next Step */}
                <div className="rounded-lg border border-teal-200 bg-teal-50/60 p-3.5">
                  <div className="text-xs font-semibold text-teal-900">
                    Suggested Next Step (Account Review)
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-teal-800">
                    {result.suggested_next_step}
                  </p>
                </div>
              </div>
            )}
          </section>
        </div>

        {/* Expandable About the Model */}
        <section className="mt-6">
          <details className="group rounded-xl border border-slate-200 bg-white shadow-2xs">
            <summary className="flex cursor-pointer list-none items-center justify-between px-5 py-4 text-sm font-semibold text-slate-800 select-none">
              <div className="flex items-center gap-2">
                <Info className="h-4 w-4 text-teal-700" />
                <span>About the Model & Evaluation Limitations</span>
              </div>
              <ChevronDown className="h-4 w-4 text-slate-400 transition-transform group-open:rotate-180" />
            </summary>

            <div className="border-t border-slate-200 px-5 py-5 text-xs text-slate-600">
              {evaluationQuery.isLoading && (
                <p className="text-slate-500">Loading saved evaluation metrics...</p>
              )}

              {evaluationQuery.isError && (
                <p className="text-rose-700">
                  Saved evaluation metrics unavailable ({extractApiError(evaluationQuery.error)}).
                </p>
              )}

              {evaluationQuery.data && (
                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">
                    {[
                      { label: "ROC-AUC", value: evaluationQuery.data.roc_auc.toFixed(3) },
                      {
                        label: "Accuracy",
                        value: `${(evaluationQuery.data.accuracy * 100).toFixed(1)}%`,
                      },
                      {
                        label: "Precision",
                        value: `${(evaluationQuery.data.precision * 100).toFixed(1)}%`,
                      },
                      {
                        label: "Recall",
                        value: `${(evaluationQuery.data.recall * 100).toFixed(1)}%`,
                      },
                      { label: "F1 Score", value: evaluationQuery.data.f1.toFixed(3) },
                      {
                        label: "Brier Score",
                        value: evaluationQuery.data.brier_score.toFixed(3),
                      },
                      {
                        label: "Cutoff",
                        value: evaluationQuery.data.optimal_threshold.toFixed(4),
                      },
                    ].map((m) => (
                      <div
                        key={m.label}
                        className="rounded-lg border border-slate-200 bg-slate-50 p-3"
                      >
                        <div className="text-[11px] text-slate-500">{m.label}</div>
                        <div className="mt-1 font-mono text-sm font-semibold text-slate-900">
                          {m.value}
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-3">
                    <div className="rounded-lg border border-slate-100 bg-slate-50/60 p-3">
                      <span className="font-medium text-slate-700">Dataset Split:</span>{" "}
                      {evaluationQuery.data.total_dataset_rows.toLocaleString()} rows (
                      {evaluationQuery.data.train_rows.toLocaleString()} train /{" "}
                      {evaluationQuery.data.test_rows.toLocaleString()} holdout test)
                    </div>
                    <div className="rounded-lg border border-slate-100 bg-slate-50/60 p-3">
                      <span className="font-medium text-slate-700">Algorithm:</span>{" "}
                      {modelInfoQuery.data
                        ? `${modelInfoQuery.data.model_type} (${modelInfoQuery.data.raw_features} raw → ${modelInfoQuery.data.transformed_features} transformed features)`
                        : "Model details unavailable"}
                    </div>
                    <div className="rounded-lg border border-slate-100 bg-slate-50/60 p-3">
                      <span className="font-medium text-slate-700">Model Version:</span>{" "}
                      <span className="font-mono">{evaluationQuery.data.model_version}</span>
                    </div>
                  </div>

                  <div className="rounded-lg border border-amber-200 bg-amber-50/70 p-3.5 text-amber-950">
                    <span className="font-semibold">Methodology Note & Limitation: </span>
                    {evaluationQuery.data.methodology_note}
                  </div>
                </div>
              )}
            </div>
          </details>
        </section>
      </div>
    </div>
  );
}
