"""Small client for the Unreal Editor MCP server (http://127.0.0.1:8000/mcp).

Usage (from the repository root, with the editor open and ModelContextProtocol.StartServer run):

    python unreal-mcp/mcp_client.py                      # prints the current level
    python unreal-mcp/mcp_client.py level                # same
    python unreal-mcp/mcp_client.py script my_script.py  # runs a Python file inside the editor

Or import it:

    import sys; sys.path.insert(0, "unreal-mcp")
    from mcp_client import Editor
    ed = Editor()
    ed.call("EditorToolset.LevelToolset", "GetCurrentLevel")
"""
import json
import sys
import urllib.request

URL = "http://127.0.0.1:8000/mcp"
PROTOCOL = "2025-06-18"


class EditorError(RuntimeError):
    pass


class Editor:
    def __init__(self, url=URL):
        self.url = url
        self.session = None
        self._next_id = 1
        self._init()

    def _post(self, body, with_session=True):
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": PROTOCOL,
        }
        if with_session and self.session:
            headers["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=600) as resp:
            sid = resp.headers.get("Mcp-Session-Id")
            raw = resp.read().decode("utf-8")
        return sid, raw

    @staticmethod
    def _parse(raw):
        # Responses are plain JSON, or an SSE stream with a "data:" line.
        text = raw
        if "data:" in raw:
            text = "\n".join(l[5:].strip() for l in raw.splitlines() if l.startswith("data:"))
        return json.loads(text)

    def _init(self):
        sid, raw = self._post({
            "jsonrpc": "2.0", "id": 0, "method": "initialize",
            "params": {"protocolVersion": PROTOCOL, "capabilities": {},
                       "clientInfo": {"name": "unreal-mcp-helper", "version": "1.0"}},
        }, with_session=False)
        self.session = sid
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def raw(self, tool, arguments, retries=12):
        """Calls a top-level MCP tool (call_tool, describe_tools, ...). Retries while the editor is busy."""
        import time
        for _ in range(retries):
            self._next_id += 1
            _, text = self._post({"jsonrpc": "2.0", "id": self._next_id, "method": "tools/call",
                                  "params": {"name": tool, "arguments": arguments}})
            msg = self._parse(text)
            result = msg.get("result", msg)
            content = result.get("content", [{}])[0].get("text", "")
            if "slow task" in content:          # editor busy: wait and retry
                time.sleep(40)
                continue
            if result.get("isError"):
                raise EditorError(content)
            return result.get("structuredContent", result)
        raise EditorError("editor stayed busy: " + content)

    def call(self, toolset, tool, **arguments):
        """Calls a toolset tool, e.g. call("EditorToolset.LevelToolset", "SaveCurrentLevel")."""
        out = self.raw("call_tool", {"toolset_name": toolset, "tool_name": tool, "arguments": arguments})
        return out.get("returnValue", out)

    def describe(self, *names):
        """Returns the input schema of the given tools (use Toolset.Tool names)."""
        return self.raw("describe_tools", {"tool_names": list(names)})

    def run_python(self, code):
        """Runs Python inside the editor. Prints go to the editor log; the last expression is returned."""
        out = self.raw("call_tool", {
            "toolset_name": "editor_toolset.toolsets.python_scripting.PythonScriptingTools",
            "tool_name": "execute_python",
            "arguments": {"script": {"content": code, "language": "Python"}},
        })
        return out.get("returnValue", out)


def main(argv):
    ed = Editor()
    if len(argv) >= 2 and argv[1] == "script":
        with open(argv[2], encoding="utf-8") as f:
            print(ed.run_python(f.read()))
    else:
        print(ed.call("EditorToolset.LevelToolset", "GetCurrentLevel"))


if __name__ == "__main__":
    main(sys.argv)
