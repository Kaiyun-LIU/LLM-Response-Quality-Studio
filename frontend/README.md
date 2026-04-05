# Evaluating LLM Rule-Following in Typologically Diverse Languages — Frontend

Date of Issue: September 2025  
Expected Completion Date: May 2026

## Project Summary

This frontend implements a lightweight tool to support experiments evaluating how well large language models (LLMs) follow explicit grammar rules across typologically diverse languages. It provides prompt input, response logging, semi-automated rule checking, visual dashboards, and a multi-language prompt template generator.

Lead Contact: Shreyank Narayana Gowda — Shreyank.narayanagowda@nottingham.ac.uk  
Additional Contact: 

## Goals

- Support experiments across at least five languages (including some closely related to English, e.g., German, and some typologically distant, e.g.,  Chinese).
- Provide a usable UI for entering prompts, running tests, logging responses, checking rules, and visualizing errors.
- Export reproducible experiment configuration and results.

## Tech Stack and Structure

- Frontend: React with JavaScript
- Package manager: npm
- Testing: Jest, React Testing Library
- Linters/formatters: ESLint, Prettier

code structure:
`App.jsx`: Main component of this project. It provides an input/output chat area, a error indicating board for current response and history/language/instruction type navigator.
`Diagram.js`: Click the hyperlink in `App.jsx` can jump to this file. It shows diagrams of analysis for all response history each language.
## Features

- Prompt editor for multi-language inputs and model parameters.
- Response recording (local storage or backend API) with metadata and timestamps
- Semi-automated rule checker to flag likely grammar or style violations (configurable rule sets per language)
- Dashboard visualizations (error counts by language/rule, timelines, heatmaps)
- Template generator for batch multi-language prompt creation and CSV/JSON export
- Export/import of experiment config and results for reproducibility

