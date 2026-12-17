# 2. External agents in the Unreal Assistant panel

**Status:** the page does not call it experimental. It depends on Unreal MCP, which is.
**Plugins:** Unreal Assistant and Unreal MCP (both on by default), plus All Toolsets or the toolsets you need.
**Platform:** Windows and macOS instructions. Linux is not mentioned.
**Version:** UE 5.9.

## What it does

The editor has a chat panel called Unreal Assistant. Normally it talks to Epic's own assistant service. You can switch it to your own agent. The panel looks the same, but the replies, model and tool calls come from your agent, on your own account and subscription.

The editor starts the agent as a local program and talks to it over the **Agent Client Protocol (ACP)**. It also connects the agent to the editor's MCP server, so the agent can edit Blueprints and other assets through MCP tools. The agent still edits C++ and other files with its own file tools.

## Supported agents

| Agent | What the editor runs | Install |
|---|---|---|
| Claude Code | `claude-agent-acp` | `npm install -g @agentclientprotocol/claude-agent-acp` |
| Codex | `codex-acp` | `npm install -g @agentclientprotocol/codex-acp` |
| Cursor | `agent acp` | Cursor CLI |
| OpenCode | `opencode acp` | OpenCode CLI |
| Custom | Your command and arguments | Any ACP agent |

The npm adapters come from the Agent Client Protocol project, not Epic. Epic has not tested local models.

Sign-in (skip if already signed in through the CLI): Claude Code `claude-agent-acp --cli auth login`, Codex `codex-acp cli login`, Cursor `agent login`, OpenCode `opencode auth login`.

## Setup

1. Install Node.js and the adapter. **On Windows**, do it as the same Windows user that runs the editor, in a normal (not admin) terminal. Restart the editor afterwards so it sees the new PATH.
2. Open Window > Unreal Assistant (or Assistant on the status bar).
3. Editor Preferences > General > Unreal Assistant > External Agent: pick the agent. For Custom, fill Custom Agent Command and Custom Agent Arguments.
4. Turn on **Use External Agent**. External Agent Status shows the path it found.
5. First use per project shows an approval prompt. Allow saves it. Don't Allow turns the feature off.
6. Switch agents with the selector in the panel's top-left. Each agent has its own chat history.
7. Claude Code's permission modes show in the prompt bar: Manual, Accept edits, Plan, Auto, Bypass permissions. Expand **Required Actions** to see each MCP tool call.

## How an agent would use it **(inferred)**

- Quick editor questions and small edits without leaving the editor ("why does this Blueprint not compile?", "list actors with no collision").
- Seeing every MCP call in Required Actions is a good way to review what the agent changes.
- For long jobs across the repo (Blender scripts, balance-manager, git), a terminal session is still simpler, because the panel is tied to one editor.

## Limits

- Connects to one editor at a time.
- Approval is stored per user, per project and per command line. Remove one: on Windows delete it from `HKCU\Software\Epic Games\Unreal Engine\AIAssistant\ApprovedAgentCommands`, then restart the editor.
- Do not put secrets in Custom Agent Command or Arguments. They show in the panel and in the editor log. Use environment variables or the agent's own config.
- Enter makes a new line. Send with the arrow button.
- The prompt bar may show the previous agent's model until the first message, because the agent starts on first send.
- Windows: npm adapters may not be found if the npm folder is not on PATH. Fix: Custom with the full `.cmd` path, or add the npm folder to the user PATH and restart the launcher.
- Agent must answer within 30 seconds of starting, or the panel reports it did not answer.
- The MCP server still has no authentication.

## Troubleshooting

| Message | Fix |
|---|---|
| Could not find `<command>` | Install the adapter, restart the editor, or use Custom with a full path. Check Node.js is on PATH. |
| "The Unreal Assistant is unavailable" | Click Reconnect or restart the editor. The chat is kept. |
| "The agent exited … before it finished replying" | Read the quoted error. If only an exit code, run `Log LogAIAssistant Verbose`, resend, read the Output Log. |
| "The agent did not answer within 30 seconds" | Check External Agent Status points at an ACP adapter. |
| Agent can't see the editor | Check the MCP server is running. |
