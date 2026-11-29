/**
 * Build with Me 19: Echo in TypeScript, with Mastra.
 *
 * Concepts: an Agent has instructions, a model and tools. A tool is a typed
 * function (zod schema in, result out) that the model can choose to call.
 * Run: npx tsx echo.ts "What is 98.6 F in Celsius?"
 */
import { fileURLToPath } from "node:url";
import { Agent } from "@mastra/core/agent";
import { createTool } from "@mastra/core/tools";
import { z } from "zod";

// Read BASE_URL, API_KEY and MODEL from the repo-root .env (built into Node, no dotenv package).
try {
  process.loadEnvFile(fileURLToPath(new URL("../.env", import.meta.url)));
} catch {
  // No .env file: fall back to variables already set in the shell.
}

// 1. A tool: a plain typed function. The zod schema tells the model what to pass in.
const fahrenheitToCelsius = createTool({
  id: "fahrenheit-to-celsius",
  description: "Convert a temperature from Fahrenheit to Celsius",
  inputSchema: z.object({ fahrenheit: z.number().describe("Temperature in Fahrenheit") }),
  outputSchema: z.object({ celsius: z.number() }),
  execute: async (input) => {
    // Plain arithmetic in code, not in the model's head: exact every time.
    const celsius = Math.round(((input.fahrenheit - 32) * 5) / 9 * 100) / 100;
    console.log(`  [tool] fahrenheit-to-celsius(${input.fahrenheit}) -> ${celsius}`);
    return { celsius };
  },
});

// 2. The agent: instructions + model + tools.
//    The model is any OpenAI-compatible endpoint, read from the same .env variables
//    as the Python episodes. `api: "chat"` uses the chat completions route.
const echo = new Agent({
  id: "echo",
  name: "Echo",
  instructions: "You are Echo. Use the tool for conversions. Keep answers short.",
  model: {
    providerId: "echo-provider",
    modelId: process.env.MODEL ?? "gpt-oss:20b-cloud",
    url: process.env.BASE_URL,
    apiKey: process.env.API_KEY,
    api: "chat",
  },
  tools: { fahrenheitToCelsius },
});

// 3. Ask a question and print the answer.
const question = process.argv.slice(2).join(" ") || "What is 98.6 Fahrenheit in Celsius?";
console.log(`You: ${question}`);
const result = await echo.generate(question);
console.log(`Echo: ${result.text}`);
