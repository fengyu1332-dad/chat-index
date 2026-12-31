![Chat Index — Pick up where you left off](assets/cover.jpg)

# Chat Index

[中文](README.md) · [Sample HTML](examples/demo.html) · [MIT](LICENSE) · v2.2.0

**Where did we leave off?** Run `$chat-index` in Codex to turn a long conversation into a clickable HTML report. Trace a decision back to its discussion, see what remains open and copy a prompt to pick up one task.

## From the index to a resume prompt

Watch the demo jump from the topic index to open tasks and expand the budget prompt. The recording uses a fictional exhibition in the Chinese interface.

![Report walkthrough](assets/walkthrough.gif)

[Overview](assets/overview.png) · [Expanded prompt](assets/prompt.png) · [Version notes](CHANGELOG.md)

## A two-minute example

An exhibition has moved to Friday. Venue and lighting total CNY 4,000. Transport is waiting on the size of the exhibits. The report keeps the reason for the date change, marks the quote request as blocked and gives the budget its own prompt. Here is a shortened translation.

> Continue the opening budget for Friday. The venue costs CNY 3,200 and lighting costs CNY 800. Recap the confirmed costs and make an itemized table. Show the confirmed subtotal. Leave transport pending instead of counting it as zero.

Download the raw [sample report](examples/demo.html) and open it locally. Select an open task at the bottom and expand its prompt. If the browser blocks clipboard access, select and copy the text manually. The sample is fictional. The interface and default prompts are in Chinese.

## Install

Use a Codex environment with skill support and Python 3.9+. The renderer needs only the standard library.

1. [Download the ZIP](https://github.com/fengyu1332-dad/chat-index/archive/refs/heads/main.zip) and extract it.
2. On Windows, run `install.cmd` or `py -3 install.py`. On macOS or Linux, run `python3 install.py` from the project root.
3. Alternatively, copy the inner `chat-index` folder to `~/.codex/skills/` or `$CODEX_HOME/skills/`.

Run `$chat-index` again in the same conversation to merge new progress into the existing report. Ask “Review T001” or “Show the resume prompt for A002” for read-only lookup. Completed and cancelled items move to the archive. Unconfirmed suggestions stay separate.

## Scope and privacy

Codex summarizes accessible messages. Python merges the structured update into the report. The script does not fetch transcripts or monitor chats in the background. Check the coverage note for gaps. A new chat may need the original attachments.

Keep the report intact. The HTML embeds history even when sections are collapsed. Keep real reports, patches and personal attachments out of version control. Use synthetic examples when filing issues.

Run `python -m unittest discover -s tests -v` from the repository root. See the [sample input](examples/demo.json) and [skill instructions](chat-index/SKILL.md).
