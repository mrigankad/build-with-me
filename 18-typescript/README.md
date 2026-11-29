# Day 19 · Echo in TypeScript
**Framework:** Mastra (`@mastra/core` 1.86) with an OpenAI-compatible model, run with `tsx`

Echo now lives in TypeScript and can call a typed tool that converts temperatures.

**You'll learn:** how a Mastra `Agent` is built from instructions, a model and tools, how a zod schema describes a tool's input, and how to point Mastra at any OpenAI-compatible endpoint.

```bash
cd 18-typescript
npm install
npx tsx echo.ts "What is 98.6 Fahrenheit in Celsius?"
```

**Try this:** add a second tool, `celsiusToFahrenheit`, and add it to the agent's `tools`. Ask a question that needs both.
