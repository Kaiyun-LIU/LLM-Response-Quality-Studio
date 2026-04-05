import { Link, useNavigate } from 'react-router-dom';
import logo from '../logo.png';
import { HistoryComponent } from '../fetch_update_components/History_FUC.js';
import { ChatComponent } from '../fetch_update_components/Chat_FUC.js';
import { ErrorsComponent } from '../fetch_update_components/Errors_FUC.js';
import useAppStore from '../store/useAppStore';
import useSessionStore from '../store/useSessionStore';
import { LANGUAGE_OPTIONS, LANGUAGE_NAMES } from '../constants';

const LANG_LABELS = { en: "English", zh: "Chinese" };

const badgeStyle = {
  display: "inline-block", padding: "2px 8px", borderRadius: "12px",
  background: "#e0f2fe", border: "1px solid #38bdf8",
  fontSize: "0.75rem", color: "#0369a1", fontWeight: "600",
};

export default function HomeLayout({
  input,
  setInput,
  showInputLangMenu,
  setShowInputLangMenu,
  commandType,
  setCommandType,
  showCommandMenu,
  setShowCommandMenu,
  texts,
  uiLang,
  setUiLang,
  handleNewSession,
  handleSend,
  isSending,
}) {
  const navigate = useNavigate();
  const { setInput: setStoreInput, constraints } = useAppStore();
  const { sid, setSid } = useSessionStore();

  const constraintBadges = [];
  if (constraints) {
    if (constraints.language)
      constraintBadges.push(`→ ${LANG_LABELS[constraints.language] || constraints.language}`);
    if (constraints.tense)
      constraintBadges.push(constraints.tense.replace(/_/g, " "));
    if (constraints.length) {
      const l = constraints.length;
      if (l.min_words && l.max_words)
        constraintBadges.push(`~${Math.round((l.min_words + l.max_words) / 2)} words`);
      else if (l.min_words) constraintBadges.push(`≥${l.min_words} words`);
      else if (l.max_words) constraintBadges.push(`≤${l.max_words} words`);
      if (l.min_sentences && l.min_sentences === l.max_sentences)
        constraintBadges.push(`${l.min_sentences} sentences`);
      if (l.min_paragraphs && l.min_paragraphs === l.max_paragraphs)
        constraintBadges.push(`${l.min_paragraphs} paragraphs`);
    }
    if (constraints.content) {
      const c = constraints.content;
      c.required?.forEach((k) => constraintBadges.push(`+keyword: ${k}`));
      c.forbidden?.forEach((k) => constraintBadges.push(`-keyword: ${k}`));
      Object.entries(c.keyword_counts || {}).forEach(([k, n]) => constraintBadges.push(`"${k}"×${n}`));
      Object.entries(c.letter_counts || {}).forEach(([lt, n]) => constraintBadges.push(`letter "${lt}"×${n}`));
    }
    if (constraints.voice_agreement) {
      const va = constraints.voice_agreement;
      if (va.voice) constraintBadges.push(`${va.voice} voice`);
      if (va.agreement) constraintBadges.push("3rd-person agreement");
    }
  }

  return (
    <div className="App">
      <div className="App-container">
        <aside className="App-sidebar">
          <div className="sidebar-top">
            <div className="lang-row">
              <div className="dropdown-container lang-item">
                <button onClick={() => setShowInputLangMenu(!showInputLangMenu)}>
                  {texts[uiLang].selectInputLanguage} ▼
                </button>
                {showInputLangMenu && (
                  <div className="dropdown-menu">
                    {LANGUAGE_OPTIONS.map(code => (
                      <button
                        key={`in-${code}`}
                        onClick={() => { setUiLang(code); setShowInputLangMenu(false); }}
                      >
                        {LANGUAGE_NAMES[uiLang][code]}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="dropdown-container command-container">
              <button onClick={() => setShowCommandMenu(!showCommandMenu)}>
                {texts[uiLang].selectCommand} ▼
              </button>
              {showCommandMenu && (
                <div className="dropdown-menu">
                  <button onClick={() => { setCommandType('rule-based'); setShowCommandMenu(false); }}>
                    {texts[uiLang].commands['rule-based']}
                  </button>
                  <button onClick={() => { setCommandType('understanding'); setShowCommandMenu(false); }}>
                    {texts[uiLang].commands['understanding']}
                  </button>
                </div>
              )}
            </div>
          </div>

          <div style={{ marginTop: "5px", display: "flex", flexDirection: "column", gap: "10px" }}>
            <Link to="/dashboard" state={{ session: sid }} className="diagram-link">
              {texts[uiLang].diagramLink}
            </Link>
            <button className="diagram-link"
              onClick={() => { if (input.trim()) setStoreInput(input); navigate("/templates"); }}
              style={{ border: "none", cursor: "pointer" }}>
              {texts[uiLang].templateLink}
            </button>
          </div>

          <div className="sidebar-bottom">
            <h2>{texts[uiLang].historyTitle}</h2>
            <HistoryComponent onSelectSession={setSid} />
            <button className="new-session-btn" onClick={handleNewSession}>+</button>
          </div>
        </aside>

        <main className="App-main">
          <header className="App-header">
            <div className="header-content">
              <img src={logo} alt="logo" className="App-logo" />
              <div>
                <h1>{texts[uiLang].headerTitle}</h1>
                <p className="subtitle">{texts[uiLang].headerSubtitle}</p>
              </div>
            </div>
          </header>

          <div className="chat-error-container">
            <div className="chat-area">
              <ChatComponent />
            </div>
            <div className="error-panel">
              <h3>{texts[uiLang].errorsTitle}</h3>
              <ErrorsComponent />
            </div>
          </div>

          <div className="input-container">
            <input
              type="text"
              placeholder={texts[uiLang].chatPlaceholder}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !isSending) handleSend(); }}
              disabled={isSending}
            />
            <button className="send-btn" onClick={handleSend} disabled={isSending}>
              {isSending ? "…" : "➤"}
            </button>
          </div>
          {constraintBadges.length > 0 && (
            <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", padding: "6px 4px" }}>
              {constraintBadges.map((b, i) => (
                <span key={i} style={badgeStyle}>{b}</span>
              ))}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
