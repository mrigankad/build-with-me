# Day 29 · Echo works while you sleep
**Framework:** APScheduler 3 (cron-style schedule) + the OpenAI-compatible SDK

Every morning Echo reads your notes folder and writes a digest, even when you are not at the keyboard.

**You'll learn:** cron-style schedules, running a job with no human watching, logging to a file, retries with backoff, and why a nightly job needs a `max_instances` guard.

```bash
uv run 28-background/echo.py --run-now        # run the digest once, right now (test this first)
uv run 28-background/echo.py                   # then leave it running: digest at 08:00 every day
uv run 28-background/echo.py --cron "* * * * *"   # same job every minute, to watch the schedule work
```

Notes go in `28-background/notes/`. Digests land in `digests/`, and every run is logged to `echo_digest.log`. The scheduler only runs while the machine is awake and the script is running, so for real overnight work use an always-on machine, or a cloud scheduled task.

**Try this:** set `BASE_URL=http://localhost:1/v1` for one `--run-now` run, then read the log to see the retries and the "giving up" lines.
