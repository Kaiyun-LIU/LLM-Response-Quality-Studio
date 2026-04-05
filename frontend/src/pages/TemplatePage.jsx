import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import useAppStore from "../store/useAppStore";
import { translations } from "../utils/translations";
import { getRuleConstraints } from "../services/api";

const LANG_OPTIONS = [
  { code: "en", label: "English" },
  { code: "zh", label: "Chinese 中文" },
];

export default function TemplatePage() {
  const { uiLang, input: storedInput, setInput, setConstraints } = useAppStore();
  const t = translations[uiLang] || translations.en;
  const lang = uiLang === "zh" ? "zh" : "en";

  const [baseTask, setBaseTask] = useState(storedInput || "");
  const [outputLang, setOutputLang] = useState("en");
  const [preview, setPreview] = useState("");
  const [ruleConfig, setRuleConfig] = useState(null);
  const [selected, setSelected] = useState({});
  const [values, setValues] = useState({});

  const navigate = useNavigate();

  useEffect(() => {
    getRuleConstraints().then(setRuleConfig).catch(console.error);
  }, []);

  const toggle = (cat, opt) =>
    setSelected((p) => ({ ...p, [`${cat}.${opt}`]: !p[`${cat}.${opt}`] }));
  const setValue = (cat, opt, v) =>
    setValues((p) => ({ ...p, [`${cat}.${opt}`]: v }));

  const buildStructuredConstraints = () => {
    const result = { language: outputLang };
    Object.entries(selected).forEach(([key, on]) => {
      if (!on) return;
      const [cat, optId] = key.split(".");
      const val = values[key];
      const defaultVal = ruleConfig?.[cat]?.options?.[optId]?.defaultValue;

      if (cat === "tense") {
        result.tense = optId;
      } else if (cat === "length") {
        if (!result.length) result.length = {};
        const count = parseInt(val) || parseInt(defaultVal) || 50;
        if (optId === "word_count") {
          const delta = Math.max(10, Math.floor(count * 0.15));
          result.length.min_words = Math.max(1, count - delta);
          result.length.max_words = count + delta;
        } else if (optId === "sentence_count") {
          result.length.min_sentences = count;
          result.length.max_sentences = count;
        } else if (optId === "paragraph_count") {
          result.length.min_paragraphs = count;
          result.length.max_paragraphs = count;
        } else if (optId === "min_words") {
          result.length.min_words = count;
        } else if (optId === "max_words") {
          result.length.max_words = count;
        }
      } else if (cat === "content") {
        if (!result.content)
          result.content = { required: [], forbidden: [], keyword_counts: {}, letter_counts: {} };
        if (optId === "required_keyword" && val)
          result.content.required.push(val);
        else if (optId === "forbidden_keyword" && val)
          result.content.forbidden.push(val);
        else if (optId === "keyword_frequency" && val?.keyword && val?.count)
          result.content.keyword_counts[val.keyword] = parseInt(val.count);
        else if (optId === "letter_frequency" && val?.letter && val?.count)
          result.content.letter_counts[val.letter] = parseInt(val.count);
      } else if (cat === "voice_agreement") {
        if (!result.voice_agreement) result.voice_agreement = {};
        if (optId === "passive_voice") result.voice_agreement.voice = "passive";
        else if (optId === "active_voice") result.voice_agreement.voice = "active";
        else if (optId === "third_person_agreement")
          result.voice_agreement.agreement = "third_person_singular";
      }
    });
    return Object.keys(result).length > 0 ? result : null;
  };

  // Auto-generate preview whenever baseTask or selections change
  const generatePreview = useCallback(() => {
    if (!baseTask.trim()) { setPreview(""); return; }
    const isZH = lang === "zh";
    const langLabel = LANG_OPTIONS.find((l) => l.code === outputLang)?.label || outputLang;
    const phrases = [isZH ? `用${langLabel}回答` : `respond in ${langLabel}`];
    if (ruleConfig) {
      Object.entries(selected).forEach(([key, on]) => {
        if (!on) return;
        const [cat, opt] = key.split(".");
        const option = ruleConfig[cat]?.options?.[opt];
        if (!option) return;
        let phrase = option.templatePhrase?.[lang] || option.templatePhrase?.en || "";
        const val = values[key];
        if (val) {
          if (typeof val === "object") {
            Object.entries(val).forEach(([k, v]) => { phrase = phrase.replace(`{${k}}`, v); });
          } else {
            phrase = phrase.replace(/\{count\}|\{keyword\}|\{letter\}/g, val);
          }
        }
        if (phrase) phrases.push(phrase);
      });
    }
    let result = baseTask.trim();
    if (phrases.length)
      result += isZH ? `，${phrases.join("，")}` : `, ${phrases.join(", ")}`;
    setPreview(result);
  }, [baseTask, lang, ruleConfig, selected, values]);

  useEffect(() => { generatePreview(); }, [generatePreview]);

  const renderInput = (cat, opt) => {
    if (!opt.hasInput || !selected[`${cat}.${opt.id}`]) return null;
    const key = `${cat}.${opt.id}`;
    const val = values[key] ?? opt.defaultValue;
    const inputStyle = {
      padding: "4px 8px", borderRadius: "6px", border: "1px solid #ddd", marginLeft: "8px",
    };
    if (opt.inputType === "number") {
      return (
        <input type="number" value={val}
          onChange={(e) => setValue(cat, opt.id, e.target.value)}
          style={{ ...inputStyle, width: "60px" }} min="1" />
      );
    }
    if (opt.inputType === "text") {
      return (
        <input type="text" value={val}
          onChange={(e) => setValue(cat, opt.id, e.target.value)}
          placeholder={opt.inputLabel?.[lang]}
          style={{ ...inputStyle, width: "100px" }} />
      );
    }
    if (opt.inputType === "keyword_count" || opt.inputType === "letter_count") {
      const field = opt.inputType === "keyword_count" ? "keyword" : "letter";
      return (
        <span style={{ marginLeft: "8px" }}>
          <input type="text" value={val?.[field] || ""}
            onChange={(e) => setValue(cat, opt.id, { ...val, [field]: e.target.value })}
            placeholder={field} style={{ ...inputStyle, width: "70px", marginLeft: 0 }} />
          <span style={{ margin: "0 4px" }}>×</span>
          <input type="number" value={val?.count || ""}
            onChange={(e) => setValue(cat, opt.id, { ...val, count: e.target.value })}
            style={{ ...inputStyle, width: "50px", marginLeft: 0 }} min="1" />
        </span>
      );
    }
    return null;
  };

  const handleUseTemplate = () => {
    setInput(baseTask.trim());
    setConstraints(buildStructuredConstraints());
    navigate("/");
  };

  return (
    <div className="App-main">
      <header className="App-header">
        <div className="header-content">
          <h1>{t.templateTitle}</h1>
          <p>{t.headerSubtitle}</p>
        </div>
      </header>

      <div style={{ display: "flex", gap: "2rem", marginTop: "1rem" }}>
        {/* Left panel */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "1rem" }}>

          {/* Base task input + output language */}
          <div style={{ background: "#f8fafc", padding: "1.5rem", borderRadius: "18px", border: "1px solid var(--line)" }}>
            <label style={{ fontWeight: "700", fontSize: "0.8rem", color: "var(--muted)", display: "block", marginBottom: "0.5rem" }}>
              {lang === "zh" ? "基础任务内容" : "BASE TASK"}
            </label>
            <textarea
              value={baseTask}
              onChange={(e) => setBaseTask(e.target.value)}
              placeholder={lang === "zh" ? "例：给我讲一个关于狗的故事" : "e.g. Tell me a short story about a dog"}
              style={{
                width: "100%", minHeight: "80px", padding: "0.8rem",
                borderRadius: "10px", border: "1px solid var(--line)",
                fontSize: "0.9rem", resize: "vertical", boxSizing: "border-box",
              }}
            />
            <label style={{ fontWeight: "700", fontSize: "0.8rem", color: "var(--muted)", display: "block", marginTop: "1rem", marginBottom: "0.4rem" }}>
              {lang === "zh" ? "输出语言" : "OUTPUT LANGUAGE"}
            </label>
            <select
              value={outputLang}
              onChange={(e) => setOutputLang(e.target.value)}
              style={{ width: "100%", padding: "0.7rem", borderRadius: "10px", border: "1px solid var(--line)", background: "white", fontSize: "0.9rem" }}
            >
              {LANG_OPTIONS.map((l) => (
                <option key={l.code} value={l.code}>{l.label}</option>
              ))}
            </select>
          </div>

          {/* Rule constraints */}
          {ruleConfig ? (
            <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "18px", border: "1px solid var(--line)", maxHeight: "420px", overflowY: "auto" }}>
              <label style={{ fontWeight: "700", fontSize: "0.8rem", color: "var(--muted)" }}>
                {lang === "zh" ? "规则约束" : "RULE CONSTRAINTS"}
              </label>
              {Object.entries(ruleConfig).map(([catId, cat]) => (
                <div key={catId} style={{ marginTop: "0.8rem" }}>
                  <div style={{ fontWeight: "600", fontSize: "0.85rem", marginBottom: "0.4rem" }}>
                    {cat.label?.[lang]}
                  </div>
                  {Object.values(cat.options).map((opt) => (
                    <div key={opt.id} onClick={() => toggle(catId, opt.id)}
                      style={{
                        display: "flex", alignItems: "center", padding: "6px 8px",
                        background: selected[`${catId}.${opt.id}`] ? "#e0f2fe" : "white",
                        borderRadius: "8px",
                        border: `1px solid ${selected[`${catId}.${opt.id}`] ? "#38bdf8" : "#ddd"}`,
                        marginBottom: "4px", cursor: "pointer",
                      }}>
                      <input type="checkbox" checked={!!selected[`${catId}.${opt.id}`]} readOnly
                        style={{ marginRight: "8px" }} />
                      <span style={{ fontSize: "0.85rem", flex: 1 }}>{opt.label?.[lang]}</span>
                      <span onClick={(e) => e.stopPropagation()}>{renderInput(catId, opt)}</span>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          ) : (
            <div style={{ padding: "1rem", color: "var(--muted)", fontSize: "0.85rem" }}>
              {lang === "zh" ? "正在加载约束配置…" : "Loading constraint config…"}
            </div>
          )}
        </div>

        {/* Right panel — preview */}
        <div style={{ flex: 1.5 }}>
          {preview ? (
            <div className="chat-area" style={{ height: "100%", border: "2px dashed var(--line)", background: "#fff" }}>
              <div className="turn-label">
                {lang === "zh" ? "将发送给 LLM 的完整 Prompt（仅供预览）" : "Full prompt sent to LLM (preview only)"}
              </div>
              <div className="message assistant"
                style={{ marginTop: "1rem", fontStyle: "italic", color: "var(--muted)", whiteSpace: "pre-wrap" }}>
                {preview}
              </div>
              <button onClick={handleUseTemplate}
                style={{
                  marginTop: "auto", padding: "1rem", borderRadius: "12px",
                  background: "var(--accent-2)", color: "white", border: "none",
                  fontWeight: "700", cursor: "pointer",
                }}>
                {t.useTemplateBtn} →
              </button>
            </div>
          ) : (
            <div style={{
              height: "100%", display: "flex", alignItems: "center", justifyContent: "center",
              color: "var(--muted)", border: "2px dashed var(--line)", borderRadius: "18px",
              textAlign: "center", padding: "20px",
            }}>
              {lang === "zh" ? "输入基础任务内容以查看预览" : "Enter a base task above to see preview"}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
