const languageTemplates = {
  translate: ({ inputLang, outputLang }) =>
    `Translate the following text from ${inputLang} to ${outputLang}:\n\n___INPUT_TEXT___`,

  tense: () =>
    `Rewrite the following sentence with the correct tense:\n\n___INPUT_TEXT___`,

  politeness: () =>
    `Rewrite the following text in a more polite tone:\n\n___INPUT_TEXT___`,

  reorder: () =>
    `Reorder the following sentence to improve readability:\n\n___INPUT_TEXT___`,

  summarize: () =>
    `Summarize the following text concisely:\n\n___INPUT_TEXT___`,
};

export default languageTemplates;
