import { API_BASE_URL } from "../constants";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed: ${path}`);
  }
  return response.json();
}

export function testPrompt({ promptText, language, constraints }) {
  const body = { prompt_text: promptText, language };
  if (constraints) body.constraints = constraints;
  return request("/api/test_prompt", { method: "POST", body: JSON.stringify(body) });
}

export function getRuleConstraints() {
  return request("/api/rule_constraints");
}

export function errorAnalysis(data) {
  return request("/api/error_analysis", { method: "POST", body: JSON.stringify(data) });
}
