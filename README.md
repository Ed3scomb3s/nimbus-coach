# Nimbus coach

Our entry for the Claude Community × HappyRobot hackathon (Madrid, 28 Nov 2026).

A coach built with Claude that improves the Nimbus Telecom sales agent on its own: it runs the adversarial tests, reads the lost calls, finds out why they were lost, changes the agent's prompt or tool descriptions on a branch, measures again, and merges and deploys only what really sells more.

## What is here

| File | What it is |
|---|---|
| `CLAUDE.md` | The coach's instructions (the loop and its rules) |
| `CHANGELOG.md` | One entry per change the coach deployed or rolled back, newest first |

## How to run it

1. Connect Claude Code to your HappyRobot org:
   ```bash
   claude mcp add --transport http happyrobot https://mcp.platform.eu.happyrobot.ai/prisma/mcp
   ```
   Then type `/mcp` in Claude Code, choose `happyrobot` and sign in with the email your invite was sent to.
2. Open Claude Code in this folder and ask it to run one coach iteration (it follows `CLAUDE.md`).

_The unattended loop runner comes next; this section is updated when it lands._
