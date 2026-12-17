# 6. Limits and security, in one place

## Status and versions

| Feature | Status | Version | Platform |
|---|---|---|---|
| Unreal MCP | Experimental | 5.9 (5.8 page exists) | Editor; Windows and Unix shells shown |
| External agents in Assistant panel | Not labelled | 5.9 | Windows, macOS (Linux not mentioned) |
| Python with agents | Not labelled; depends on MCP | 5.9 | Editor |
| PCG with LLMs | Experimental | 5.9 docs, links 5.8 | Editor |
| Unreal Canvas | Experimental | 5.9 **Preview** | Editor; NVIDIA 8 GB+; some local models Windows x64 only |

Epic's general line for experimental features: learn them, but use caution when shipping with them.

## Where agents can and cannot work

| Context | What works |
|---|---|
| Editor open | Everything |
| Commandlet / `UnrealEditor-Cmd` | Server does not auto-start **(inferred: use your existing `-ExecutePythonScript` scripts there instead)** |
| Cooked or Shipping build | Only `AIRuntimeCallable` tools (NavMesh, Scene Capture, Console, Widget Finder, Perf, Input) |
| Android device | Not covered by Epic's pages **(inferred: treat as not available)** |

## Technical limits

- Transport: Streamable HTTP and SSE only.
- MCP Prompts not supported; no engine Resources.
- One tool call at a time, on the game thread. **(inferred)** A long call freezes the editor while it runs.
- Client timeouts (Claude Code about 120 s). Use progress tokens or cancel.
- New C++ tools need an editor restart (Live Coding misses new `UFUNCTION`s).
- Python toolset changes need reload, `ModelContextProtocol.RefreshTools`, maybe a reconnect.
- Editor restart drops clients.
- PCG tools return full results; keep requests narrow.

## Security

- **No authentication on the MCP server.** Any local process, and any browser page from an allowed origin (`localhost`, `127.0.0.1`, `[::1]` plus Additional Allowed Origins), can call editor tools.
- Bound to loopback by default (`[HTTPServer.Listeners] DefaultBindAddress = 127.0.0.1`). Setting it to `any` exposes the editor to your network. Don't.
- Origin allow-list protects against DNS rebinding. Keep Additional Allowed Origins empty unless you need it.
- Do not put secrets in the Assistant panel's Custom Agent fields; they appear in the panel and log.
- `execute_python` is Execute mode and can do anything the editor can.
- Canvas provider keys: environment variables or a keys file override Settings.

**(inferred)** Practical rules:

1. Stop the server (`ModelContextProtocol.StopServer`) when you run untrusted local dev servers or browse local web apps.
2. Keep "read first, write on approval". Access modes (Read / Write / Execute) make this easy for a client to enforce.
3. Confirm the project via the `initialize` instance info before any write.

## Costs

- MCP, Python and PCG: free, beyond your agent's own subscription.
- Semantic Search: needs an embedding API key.
- Canvas: generation billed per provider; agent use may be billed separately.
