# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.50", "python-dotenv>=1.0", "apscheduler>=3.11,<4"]
# ///
"""Build with Me 28: Echo works while you sleep.

Concepts: a scheduler with cron-style times, a job that runs with no human watching,
logging to a file (you read the log in the morning), retries with backoff,
and a "run now" flag so you can test the job without waiting for 8 AM.
Run the job once, right now:   uv run 28-background/echo.py --run-now
Run on the schedule (Ctrl+C):  uv run 28-background/echo.py
Test the schedule quickly:     uv run 28-background/echo.py --cron "* * * * *"
"""
import argparse, logging, os, sys, time
from datetime import datetime
from pathlib import Path
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
NOTES = HERE / "notes"              # drop .md or .txt files here
DIGESTS = HERE / "digests"          # every run writes one digest file here
LOG = HERE / "echo_digest.log"      # the morning read: what ran, what failed, why
MAX_TRIES = 3                       # a nightly job should survive a bad minute, not a bad hour

# max_retries=0: the SDK would retry quietly on its own; we retry ourselves so every attempt shows in the log.
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"), max_retries=0)
MODEL = os.getenv("MODEL")

# Log to a file AND the screen. When it runs by itself, the file is all you will see.
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler(sys.stdout)])
log = logging.getLogger("echo")


def summarise(text: str) -> str:
    reply = client.chat.completions.create(model=MODEL, messages=[
        {"role": "system", "content": "You are Echo. Summarise the note in two short plain-text bullet points."},
        {"role": "user", "content": text}])
    return (reply.choices[0].message.content or "").strip()


def with_retries(fn, *args):
    """Models and networks fail at random. Try again, waiting a little longer each time."""
    for attempt in range(1, MAX_TRIES + 1):
        try:
            return fn(*args)
        except Exception as e:      # broad on purpose: one bad call must not kill the whole digest
            if attempt == MAX_TRIES:
                raise
            wait = 2 ** attempt     # 2s, then 4s: backoff gives a flaky server time to recover
            log.warning("attempt %d failed (%s), retrying in %ss", attempt, e, wait)
            time.sleep(wait)


def daily_digest():
    """The job the scheduler runs. Safe to call by hand too (that is what --run-now does)."""
    started = datetime.now()
    files = sorted(p for p in NOTES.glob("*") if p.suffix in {".md", ".txt"})
    if not files:
        log.warning("no notes in %s, nothing to do", NOTES)
        return None
    log.info("digest started: %d notes", len(files))
    sections, failed = [], []
    for f in files:
        try:
            summary = with_retries(summarise, f.read_text(encoding="utf-8"))
            sections.append(f"## {f.stem}\n\n{summary}\n")
            log.info("summarised %s", f.name)
        except Exception as e:      # one note failing is recorded, and the others still get done
            failed.append(f.name)
            log.error("giving up on %s: %s", f.name, e)
    if not sections:
        log.error("digest not written: every note failed")
        return None
    DIGESTS.mkdir(exist_ok=True)
    out = DIGESTS / f"digest-{started:%Y-%m-%d_%H%M%S}.md"
    header = f"# Echo digest, {started:%A %d %B %Y, %H:%M}\n\n"
    if failed:
        header += f"Could not summarise: {', '.join(failed)}\n\n"
    out.write_text(header + "\n".join(sections), encoding="utf-8")
    log.info("wrote %s (%d ok, %d failed, %.1fs)", out.name, len(sections), len(failed),
             (datetime.now() - started).total_seconds())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-now", action="store_true", help="run the digest once and exit")
    ap.add_argument("--cron", default=os.getenv("DIGEST_CRON", "0 8 * * *"),
                    help="cron time in local time, default every day at 08:00")
    args = ap.parse_args()
    if args.run_now:
        daily_digest()
        return
    trigger = CronTrigger.from_crontab(args.cron)
    # max_instances=1: if yesterday's run is still going, don't start a second copy.
    # misfire_grace_time: if the laptop was asleep at 08:00, still run when it wakes (up to 1 hour late).
    sched = BlockingScheduler()
    sched.add_job(daily_digest, trigger, id="digest", max_instances=1, misfire_grace_time=3600)
    nxt = trigger.get_next_fire_time(None, datetime.now(trigger.timezone))
    log.info("Echo is scheduled with '%s'. Next digest at %s. Ctrl+C to stop.", args.cron, nxt)
    try:
        sched.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("stopped")


if __name__ == "__main__":
    main()
