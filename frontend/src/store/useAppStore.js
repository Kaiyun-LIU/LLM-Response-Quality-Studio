import { create } from "zustand";


const useAppStore = create((set) => ({
  input: "",
  setInput: (v) => set({ input: v }),

  uiLang: "en",
  setUiLang: (lang) => set({ uiLang: lang }),

  outputLanguage: "en",
  setOutputLanguage: (v) => set({ outputLanguage: v }),

  instructionType: "General",
  setInstructionType: (v) => set({ instructionType: v }),

  // Structured constraints built from template UI; null = free-form input
  constraints: null,
  setConstraints: (v) => set({ constraints: v }),
}));

export default useAppStore;
