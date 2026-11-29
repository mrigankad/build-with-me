# /// script
# requires-python = ">=3.11"
# dependencies = ["crewai>=0.80", "httpx>=0.27", "python-dotenv>=1.0"]
# ///
"""Build with Me 10: Echo gets a team of helpers. CrewAI.

Concepts: agents (a role, a goal, tools), tasks (what to do, what "done" looks like),
a crew (who runs which task, in what order), and context (one task reads another's output).
Run: uv run 10-team/echo.py "Solar power in India"
"""
import logging, os, sys, urllib.parse
os.environ.setdefault("OTEL_SDK_DISABLED", "true")    # no telemetry for a teaching script
os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")  # otherwise CrewAI asks "share this trace?" and waits
import httpx
from dotenv import load_dotenv
from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
# Non-OpenAI models have no native token counter, so CrewAI warns on every call. Harmless: silence it.
logging.getLogger("crewai.llms.base_llm").setLevel(logging.ERROR)

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")

# CrewAI talks to models through LiteLLM. The "openai/" prefix means "speak the OpenAI API",
# and base_url sends it to ANY OpenAI-compatible provider from .env. Every agent shares this LLM.
llm = LLM(model=f"openai/{os.getenv('MODEL')}", base_url=os.getenv("BASE_URL"),
          api_key=os.getenv("API_KEY"), temperature=0.2)


# ---------- 1. A tool for the researcher: free, no key (Wikipedia's REST summary) ----------
@tool("wikipedia_summary")
def wikipedia_summary(topic: str) -> str:
    """Get the opening summary of the Wikipedia article for a topic. Use it to find facts."""
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(topic.replace(" ", "_"))
    r = httpx.get(url, headers={"User-Agent": "build-with-me-course/1.0"}, timeout=15, follow_redirects=True)
    if r.status_code != 200:
        return f"No Wikipedia article found for '{topic}'."
    return r.json().get("extract", "No summary text.")


# ---------- 2. The helpers: each has ONE job, a role and a backstory that shapes its style ----------
researcher = Agent(
    role="Researcher",
    goal="Find three solid, specific facts about {topic}",
    backstory="You check facts before anyone repeats them. You only state what a source said.",
    tools=[wikipedia_summary], llm=llm, allow_delegation=False,
)
writer = Agent(
    role="Writer",
    goal="Turn the research into a short brief for a busy manager",
    backstory="You write plain English. No hype, no jargon, no claims the research does not support.",
    llm=llm, allow_delegation=False,
)

# ---------- 3. The tasks: what to do and what "done" looks like ----------
research_task = Task(
    description="Research {topic}. Use the wikipedia_summary tool. List three facts, each with a one-line note on what it came from.",
    expected_output="A bullet list of three facts with sources.",
    agent=researcher,
)
write_task = Task(
    description="Using ONLY the research, write a brief of about 120 words on {topic}. Start with a title line. "
                 "If the research found nothing, write one sentence saying the search found no article, and stop. "
                 "Never claim something does not exist, only what the search did or did not find.",
    expected_output="A titled brief of about 120 words.",
    agent=writer,
    context=[research_task],          # the writer receives the researcher's output as input
)

# ---------- 4. The crew: run the tasks in order and return the last result ----------
crew = Crew(agents=[researcher, writer], tasks=[research_task, write_task],
            process=Process.sequential, verbose=False)


if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or "Solar power in India"
    print(f"Echo's team is briefing on: {topic}\n")
    result = crew.kickoff(inputs={"topic": topic})
    print(result.raw)
