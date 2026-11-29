# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "semantic-kernel>=1.36,<1.41",
#   # Semantic Kernel 1.36 to 1.40 pin pydantic below 2.12. Python 3.14 has no
#   # prebuilt pydantic-core for those pins, so uv would try to compile Rust.
#   "pydantic>=2.11,<2.12",
#   "httpx>=0.27",
#   "openai>=1.50",
#   "python-dotenv>=1.0",
# ]
# ///
"""Build with Me 22: Echo joins the office. Microsoft Semantic Kernel.

Concepts: a plugin (a class of functions the kernel can call), kernel_function
descriptions (the model reads them to pick a tool), automatic function calling,
and a filter that lets us see each call.
Run: uv run 22-office/office.py
"""
import asyncio, datetime, os, sys
from dotenv import load_dotenv
from openai import AsyncOpenAI
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai import FunctionChoiceBehavior
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion, OpenAIChatPromptExecutionSettings
from semantic_kernel.contents import ChatHistory
from semantic_kernel.filters import FilterTypes, FunctionInvocationContext
from semantic_kernel.functions import kernel_function

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")


# ---------- 1. A plugin: a group of office skills ----------
class OfficePlugin:
    """Office helpers. Each @kernel_function is a tool the model can call."""

    def __init__(self, chat: OpenAIChatCompletion):
        # Some helpers need prose written, so they ask the model directly.
        # We pass the service in: a Kernel parameter would leak into the tool schema.
        self.chat = chat

    async def _ask_model(self, prompt: str) -> str:
        history = ChatHistory()
        history.add_user_message(prompt)
        reply = await self.chat.get_chat_message_content(
            chat_history=history, settings=OpenAIChatPromptExecutionSettings())
        return str(reply)

    @kernel_function(name="draft_email",
                     description="Draft a short work email from a list of bullet points.")
    async def draft_email(self, points: str, tone: str = "polite") -> str:
        return await self._ask_model(
            f"Write a {tone} work email. Use only these facts, no invented details.\n"
            f"Points:\n{points}\nReturn the subject line, then the body.")

    @kernel_function(name="summarise_meeting",
                     description="Turn raw meeting notes into a short summary and a list of actions with owners.")
    async def summarise_meeting(self, notes: str) -> str:
        return await self._ask_model(
            "From these meeting notes, give a 2-line summary, then a bulleted list "
            "'Action - owner - due date'. Write 'no owner' or 'no date' when unknown.\n"
            f"Notes:\n{notes}")

    @kernel_function(name="next_working_day",
                     description="The next Monday-to-Friday date after a given YYYY-MM-DD date (default: today).")
    def next_working_day(self, from_date: str = "") -> str:
        # Plain Python, no model: deterministic answers should not depend on the model.
        day = datetime.date.fromisoformat(from_date) if from_date else datetime.date.today()
        day += datetime.timedelta(days=1)
        while day.weekday() >= 5:          # 5 = Saturday, 6 = Sunday
            day += datetime.timedelta(days=1)
        return day.isoformat()


# ---------- 2. The kernel: model service + plugins ----------
def build_kernel() -> Kernel:
    kernel = Kernel()
    # The OpenAI connector takes an AsyncOpenAI client, so we point that client at
    # BASE_URL. Any OpenAI-compatible provider works, same as every other episode.
    client = AsyncOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
    chat = OpenAIChatCompletion(ai_model_id=os.getenv("MODEL"), async_client=client)
    kernel.add_service(chat)
    kernel.add_plugin(OfficePlugin(chat), plugin_name="office")

    @kernel.filter(FilterTypes.FUNCTION_INVOCATION)
    async def show_calls(context: FunctionInvocationContext, next):
        # Filters run around every function call. Handy for logs, or for asking the user first.
        await next(context)
        print(f"  [tool] {context.function.plugin_name}.{context.function.name} -> "
              f"{str(context.result)[:70]!r}")
    return kernel


# ---------- 3. The conversation loop ----------
async def ask(kernel: Kernel, history: ChatHistory, question: str) -> str:
    history.add_user_message(question)
    chat = kernel.get_service(type=OpenAIChatCompletion)
    # auto-invoke: the model picks a plugin function, the kernel runs it, and the
    # result goes back to the model until it writes a normal answer.
    settings = OpenAIChatPromptExecutionSettings(function_choice_behavior=FunctionChoiceBehavior.Auto())
    reply = await chat.get_chat_message_content(chat_history=history, settings=settings, kernel=kernel)
    history.add_assistant_message(str(reply))
    return str(reply)


async def main():
    kernel = build_kernel()
    history = ChatHistory()
    # The system prompt tells the model to hand office jobs to the plugin, not to improvise them.
    history.add_system_message("You are Echo, an office helper. For drafting, summaries and dates, "
                               "call the office tools. Keep answers short and never invent facts.")
    if len(sys.argv) > 1:                  # one-shot: uv run 22-office/office.py "question"
        print("Echo:", await ask(kernel, history, " ".join(sys.argv[1:])))
        return
    print("Echo can draft emails, summarise meetings and find the next working day. 'quit' to stop.")
    while (q := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
        print("Echo:", await ask(kernel, history, q))


if __name__ == "__main__":
    asyncio.run(main())
