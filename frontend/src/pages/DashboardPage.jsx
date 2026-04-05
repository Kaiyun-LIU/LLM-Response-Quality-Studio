import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import useAppStore from "../store/useAppStore";
import { translations } from "../utils/translations";
import { supabase } from "../database/supabase";
import { errorAnalysis } from "../services/api";
import {
  BarChart, Bar, PieChart, Pie, Cell, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from "recharts";

const PALETTE = [
  "#6366f1", "#f59e0b", "#10b981", "#3b82f6", "#ec4899",
  "#8b5cf6", "#f97316", "#14b8a6", "#ef4444", "#84cc16",
];
const ruleColor = (_, i) => PALETTE[i % PALETTE.length];

const cardStyle = {
  background: "white", padding: "1.5rem", borderRadius: "18px",
  border: "1px solid var(--line)", boxShadow: "var(--shadow)",
};
const chartTitle = {
  margin: "0 0 1rem", fontSize: "0.8rem", fontWeight: "700",
  color: "var(--muted)", textTransform: "uppercase", letterSpacing: "0.05em",
};

function EmptyChart({ message = "No data yet." }) {
  return (
    <div style={{ height: 220, display: "flex", alignItems: "center", justifyContent: "center", color: "#10b981", fontWeight: "600" }}>
      {message}
    </div>
  );
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const { uiLang } = useAppStore();
  const t = translations[uiLang] || translations.en;

  const [loading, setLoading] = useState(true);
  const [analysis, setAnalysis] = useState(null);
  const [fetchError, setFetchError] = useState(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [sessionsRes, errorsRes] = await Promise.all([
          supabase.from("Sessions").select("sid, title"),
          supabase.from("Errors").select("sid, turn, message"),
        ]);
        const sessions = sessionsRes.data || [];
        const errors = errorsRes.data || [];
        if (errors.length === 0) { setAnalysis(null); return; }

        setAnalysis(await errorAnalysis({ sessions, errors }));
      } catch (err) {
        console.error(err);
        setFetchError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return (
    <div className="App-main" style={{ justifyContent: "center", alignItems: "center" }}>
      <p>Loading analytics…</p>
    </div>
  );
  if (fetchError) return (
    <div className="App-main" style={{ justifyContent: "center", alignItems: "center" }}>
      <p style={{ color: "#b91c1c" }}>Failed to load analysis: {fetchError}</p>
      <button className="diagram-link" onClick={() => navigate("/")} style={{ marginTop: "1rem", border: "none" }}>← {t.returnBtn}</button>
    </div>
  );
  if (!analysis) return (
    <div className="App-main" style={{ justifyContent: "center", alignItems: "center" }}>
      <p style={{ color: "var(--muted)" }}>No test data yet. Run some prompts first.</p>
      <button className="diagram-link" onClick={() => navigate("/")} style={{ marginTop: "1rem", border: "none" }}>← {t.returnBtn}</button>
    </div>
  );

  const { summary, pass_rate_by_rule, error_type_distribution, errors_by_turn, failures_by_session } = analysis;
  const allRules = [...new Set(failures_by_session.flatMap(s => Object.keys(s).filter(k => k !== "session")))];

  return (
    <div className="App-main">
      <header className="App-header">
        <div className="header-content">
          <h1>{t.errorAnalysis}</h1>
          <p>{t.headerSubtitle}</p>
        </div>
      </header>

      {/* Summary cards */}
      <div style={{ display: "flex", gap: "1.5rem", marginBottom: "1.5rem" }}>
        <div style={{ ...cardStyle, flex: 1 }}>
          <div style={{ fontSize: "0.8rem", fontWeight: "700", color: "var(--muted)", textTransform: "uppercase" }}>{t.totalTasks}</div>
          <div style={{ fontSize: "2rem", fontWeight: "800", color: "var(--accent-2)", marginTop: "0.5rem" }}>{summary.total_checks}</div>
        </div>
        <div style={{ ...cardStyle, flex: 1 }}>
          <div style={{ fontSize: "0.8rem", fontWeight: "700", color: "var(--muted)", textTransform: "uppercase" }}>{t.ruleDeviations}</div>
          <div style={{ fontSize: "2rem", fontWeight: "800", color: "#b91c1c", marginTop: "0.5rem" }}>{summary.total_failed}</div>
        </div>
        <div style={{ ...cardStyle, flex: 1 }}>
          <div style={{ fontSize: "0.8rem", fontWeight: "700", color: "var(--muted)", textTransform: "uppercase" }}>{t.accuracyRate}</div>
          <div style={{ fontSize: "2rem", fontWeight: "800", color: "#059669", marginTop: "0.5rem" }}>{summary.overall_accuracy}%</div>
        </div>
      </div>

      {/* 2×2 chart grid */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.5rem" }}>

        {/* Chart 1 — Pass rate by rule */}
        <div style={cardStyle}>
          <p style={chartTitle}>Pass Rate by Rule</p>
          {pass_rate_by_rule.length === 0 ? <EmptyChart /> : (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={pass_rate_by_rule} layout="vertical" margin={{ left: 10, right: 36 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" domain={[0, 100]} tickFormatter={v => `${v}%`} fontSize={11} />
                <YAxis type="category" dataKey="rule" fontSize={11} width={72} />
                <Tooltip formatter={v => [`${v}%`, "Pass rate"]} />
                <Bar dataKey="pass_rate" radius={[0, 4, 4, 0]} label={{ position: "right", fontSize: 10, formatter: v => `${v}%` }}>
                  {pass_rate_by_rule.map((entry, i) => (
                    <Cell key={i} fill={entry.pass_rate >= 70 ? "#10b981" : entry.pass_rate >= 40 ? "#f59e0b" : "#ef4444"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Chart 2 — Rule failure distribution (pie) */}
        <div style={cardStyle}>
          <p style={chartTitle}>Rule Failure Distribution</p>
          {error_type_distribution.length === 0 ? <EmptyChart message="No failures recorded!" /> : (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={error_type_distribution} dataKey="count" nameKey="rule"
                  cx="50%" cy="50%" outerRadius={80}
                  label={({ rule, percent }) => `${rule} ${(percent * 100).toFixed(0)}%`}
                  labelLine fontSize={10}>
                  {error_type_distribution.map((entry, i) => (
                    <Cell key={i} fill={ruleColor(entry.rule, i)} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Chart 3 — Errors by turn */}
        <div style={cardStyle}>
          <p style={chartTitle}>Error Frequency by Conversation Turn</p>
          {errors_by_turn.length === 0 ? <EmptyChart /> : (
            <ResponsiveContainer width="100%" height={220}>
              <LineChart data={errors_by_turn} margin={{ bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="turn" label={{ value: "Turn", position: "insideBottom", offset: -4, fontSize: 11 }} fontSize={11} />
                <YAxis allowDecimals={false} fontSize={11} />
                <Tooltip />
                <Line type="monotone" dataKey="errors" stroke="#6366f1" strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Chart 4 — Failures by session */}
        <div style={cardStyle}>
          <p style={chartTitle}>Rule Failures by Session</p>
          {failures_by_session.length === 0 ? <EmptyChart message="No failures recorded!" /> : (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={failures_by_session} margin={{ bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="session" fontSize={9} tick={{ angle: -20, textAnchor: "end" }} height={50} interval={0} />
                <YAxis allowDecimals={false} fontSize={11} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: "0.75rem" }} />
                {allRules.map((rule, i) => (
                  <Bar key={rule} dataKey={rule} fill={ruleColor(rule, i)} />
                ))}
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

      </div>

      <button className="diagram-link" onClick={() => navigate("/")}
        style={{ marginTop: "1.5rem", width: "fit-content", alignSelf: "center", border: "none" }}>
        ← {t.returnBtn}
      </button>
    </div>
  );
}
