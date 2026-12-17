---
title: "goCommander"
weight: 10
date: 2026-12-17T09:54:32-05:00
categories:
    - diary
tags:
    - ai
    - vibecoding
    - nas

---
У мене є нестандартний NAS, на який я не зміг поставити Midnight Commander.

Тому довелося його написати.
<!--more-->
Ну як, написати - попросити Claude Code це зробити.

Тепер є бідненький двопанельний менеджер, написаний на golang і який має запускатися будь-де:

https://github.com/disfinder/go-commander


![screenshot](image.png)

## Трошки статистики від Клода

### How it was checked

- About 16 million fuzz executions across 7 fuzz tests.
- 55,000 random copy and move jobs with every file accounted for afterwards (40,000 on macOS, 15,000 on Linux).
- Roughly 130 mutation checks, where a fix is taken out to see that a test notices. That is my own rough count.
- It ran on macOS, Linux (arm64 container and amd64 on GitHub), Windows (GitHub) and js/wasm under Node.js.

### What found the bugs

- Independent review: 15 findings, all real, three of them ways to lose a file in a copy or move.
- Fuzzing: 2.
- The random file test: 1.
- Driving the real binary in tmux: 1 (Esc typed twice did nothing).
- Lost keystrokes on macOS: 1 q in 10 typed into less was swallowed before the fix, 0 in 45 after.
- First Windows run ever: 7 of 10 packages passed unchanged, and it showed 1 real gap.

### The session

- Ten short messages, four of them a pick from a list.
- Claude Fable 5 (model claude-fable-5-2) in Claude Code, effort set to max.
- About 31 hours of wall-clock time from the first commit to publication.
- The context ran out once and the session continued from a summary.
- Four subagents. The three with known totals used more than 1.5 million tokens; the review alone took 532,740 tokens, 123 tool calls and 95 minutes.
- One change of direction: from a port of Midnight Commander to an original program.

