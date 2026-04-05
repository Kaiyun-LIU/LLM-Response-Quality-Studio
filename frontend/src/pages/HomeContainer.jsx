import { useState } from "react";
import { insertChat } from "../fetch_update_components/Chat_FUC.js";
import { insertError } from "../fetch_update_components/Errors_FUC.js";
import { insertSession } from "../fetch_update_components/History_FUC.js";
import HomeLayout from "./HomeLayout";
import { testPrompt } from "../services/api";
import useAppStore from "../store/useAppStore";
import useSessionStore from "../store/useSessionStore";
import { translations } from "../utils/translations";

export default function HomeContainer() {
  const { uiLang, setUiLang, constraints, setConstraints } = useAppStore();
  const { uid, setSid } = useSessionStore();
  const session = useSessionStore((s) => s.session);

  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [showInputLangMenu, setShowInputLangMenu] = useState(false);
  const [commandType, setCommandType] = useState("rule-based");
  const [showCommandMenu, setShowCommandMenu] = useState(false);

  const handleNewSession = async () => {
    const nsid = await insertSession(uid);
    if (nsid) setSid(nsid);
  };

  const handleSend = async () => {
    if (input.trim() === "" || isSending) return;
    const userInput = input;
    setInput("");
    setIsSending(true);
    await insertChat(userInput, false);

    try {
      const priorTurns = Array.isArray(session?.messages)
        ? session.messages.filter((m) => m && m.llm).length
        : 0;
      const nextTurn = priorTurns + 1;

      const language = constraints?.language || "en";
      const data = await testPrompt({ promptText: userInput, language, constraints });
      if (constraints) setConstraints(null);

      await insertChat(data.llm_response, true);

      if (data.evaluations && data.evaluations.length > 0) {
        data.evaluations.forEach((rule) => {
          const prefix = rule.passed ? "✓" : "✗";
          insertError(`${prefix} [${rule.rule_name.toUpperCase()}] ${rule.message}`, nextTurn);
        });
      } else if (data.passed === false) {
        insertError(data.message, nextTurn);
      }
    } catch (error) {
      console.error("Error calling Flask API:", error);
    } finally {
      setIsSending(false);
    }
  };

  return (
    <HomeLayout
      input={input}
      setInput={setInput}
      showInputLangMenu={showInputLangMenu}
      setShowInputLangMenu={setShowInputLangMenu}
      commandType={commandType}
      setCommandType={setCommandType}
      showCommandMenu={showCommandMenu}
      setShowCommandMenu={setShowCommandMenu}
      texts={translations}
      uiLang={uiLang}
      setUiLang={setUiLang}
      handleNewSession={handleNewSession}
      handleSend={handleSend}
      isSending={isSending}
    />
  );
}
