export const API_BASE_URL = process.env.REACT_APP_API_BASE_URL;

if (!API_BASE_URL) {
  throw new Error("Missing API base URL environment variable.");
}

export const LANGUAGE_OPTIONS = ["zh", "en"];

export const LANGUAGE_NAMES = {
  en: { zh: "Chinese", en: "English" },
  zh: { zh: "中文", en: "英语" },
};
