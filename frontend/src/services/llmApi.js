import { API_BASE_URL } from "../constants";

export async function sendPrompt({ promptText, language, constraints }) {
  const body = { prompt_text: promptText, language };
  if (constraints) body.constraints = constraints;
  const response = await fetch(`${API_BASE_URL}/api/test_prompt`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || "LLM request failed");
  }

  return response.json();
}
