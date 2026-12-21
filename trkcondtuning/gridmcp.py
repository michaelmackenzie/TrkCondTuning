"""
Minimal client for the prodtools MCP stdio servers (the grid backend's only way to the grid).

The servers are started from a prodtools checkout: <root>/mcp/scripts/start_write_mcp.sh (submit_once,
...) and start_mcp.sh (read-only: run_status, ...). The checkout comes from the environment:
$TCT_PRODTOOLS, else $MU2EBO_PRODTOOLS. The scripts pick their own interpreter (the checkout's mcp/.venv);
this client needs the `mcp` package in the interpreter TCT runs in (pyenv ana 2.8.0 has mcp 2; rootana
2.5.0 has none).

Each server is spawned on first use and kept for the life of the client (starting one sources the muse
environment: several seconds). Calls are synchronous; a background thread runs the asyncio loop.
The unit tests replace this client by a fake with the same `call(server, tool, **args)` method.
"""
from __future__ import annotations

import asyncio
import json
import os
import threading
from typing import Any, Dict, Optional

ENV_VARS = ("TCT_PRODTOOLS", "MU2EBO_PRODTOOLS")
SCRIPTS = {"write": "start_write_mcp.sh", "read": "start_mcp.sh"}
CALL_TIMEOUT_S = 600.0
START_TIMEOUT_S = 300.0


class GridError(RuntimeError):
    """Anything that stops the grid backend: missing checkout / mcp / credentials, a refused tool call.
    kind: the prodtools error kind when the server refused (not_found, auth_expired, ...), else None."""

    def __init__(self, message: str, kind: Optional[str] = None):
        super().__init__(message)
        self.kind = kind


def prodtools_root(environ: Optional[Dict[str, str]] = None) -> str:
    """The prodtools checkout ($TCT_PRODTOOLS, else $MU2EBO_PRODTOOLS); GridError if unset or not a checkout."""
    env = os.environ if environ is None else environ
    for var in ENV_VARS:
        root = env.get(var)
        if root:
            if not os.path.isfile(os.path.join(root, "mcp", "scripts", SCRIPTS["write"])):
                raise GridError(f"${var}={root} is not a prodtools checkout (no mcp/scripts/{SCRIPTS['write']})")
            return os.path.abspath(root)
    raise GridError("the grid backend needs a prodtools checkout: set TCT_PRODTOOLS (or MU2EBO_PRODTOOLS) "
                    "to it; it must provide mcp/scripts/start_write_mcp.sh and start_mcp.sh")


def _check_error_block(reply: Dict, what: str) -> Dict:
    """prodtools reports a refusal as {"error": {"kind", "message", "remedy"}} (not as an MCP error)."""
    err = reply.get("error") if set(reply) == {"error"} else None
    if isinstance(err, dict):
        raise GridError(f"{what} refused ({err.get('kind')}): {err.get('message')} {err.get('remedy') or ''}".strip(),
                        err.get("kind"))
    return reply


def parse_reply(result: Any, what: str = "tool") -> Dict:
    """The dict a tool call returned (structured content, else the JSON text); GridError for an error reply."""
    return _check_error_block(_reply_dict(result, what), what)


def _reply_dict(result: Any, what: str) -> Dict:
    texts = [getattr(c, "text", "") for c in (getattr(result, "content", None) or [])]
    if getattr(result, "is_error", None) or getattr(result, "isError", None):
        raise GridError(f"{what} refused: {' '.join(t for t in texts if t)[:2000]}")
    structured = getattr(result, "structured_content", None) or getattr(result, "structuredContent", None)
    if isinstance(structured, dict):
        # FastMCP wraps non-object returns as {"result": ...}
        return structured["result"] if set(structured) == {"result"} and isinstance(structured["result"], dict) \
            else structured
    for t in texts:
        try:
            out = json.loads(t)
        except ValueError:
            continue
        if isinstance(out, dict):
            return out
    raise GridError(f"{what}: no JSON reply (got {' '.join(texts)[:500]!r})")


class _Server:
    """One spawned stdio server and the event loop thread that talks to it."""

    def __init__(self, script: str, name: str):
        self.script, self.name = script, name
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._thread: Optional[threading.Thread] = None
        self._session = None
        self._stop: Optional[asyncio.Event] = None
        self._ready = threading.Event()
        self._error: Optional[BaseException] = None

    def start(self) -> None:
        try:
            from mcp import ClientSession, StdioServerParameters  # noqa: F401
            from mcp.client.stdio import stdio_client  # noqa: F401
        except ImportError:
            raise GridError("the grid backend needs the `mcp` package: run TCT under pyenv ana 2.8.0 "
                            "(rootana has none)")
        self._thread = threading.Thread(target=self._run, name=f"prodtools-{self.name}", daemon=True)
        self._thread.start()
        if not self._ready.wait(START_TIMEOUT_S):
            raise GridError(f"prodtools {self.name} server did not start in {START_TIMEOUT_S:.0f} s ({self.script})")
        if self._error is not None:
            raise GridError(f"prodtools {self.name} server failed to start ({self.script}): {self._error}")

    def _run(self) -> None:
        asyncio.run(self._main())

    async def _main(self) -> None:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        self._loop = asyncio.get_running_loop()
        self._stop = asyncio.Event()
        try:
            params = StdioServerParameters(command="bash", args=[self.script], env=dict(os.environ))
            async with stdio_client(params) as (r, w):
                async with ClientSession(r, w) as session:
                    await session.initialize()
                    self._session = session
                    self._ready.set()
                    await self._stop.wait()
        except BaseException as e:   # reported to start() / call()
            self._error = e
            self._session = None
        finally:
            self._ready.set()

    def call(self, tool: str, args: Dict[str, Any]) -> Dict:
        if self._session is None:
            raise GridError(f"prodtools {self.name} server is not running"
                            + (f": {self._error}" if self._error else ""))
        fut = asyncio.run_coroutine_threadsafe(self._session.call_tool(tool, args), self._loop)
        try:
            result = fut.result(CALL_TIMEOUT_S)
        except Exception as e:
            raise GridError(f"prodtools {self.name}.{tool} failed: {e!r}")
        return parse_reply(result, f"prodtools {tool}")

    def close(self) -> None:
        if self._loop is not None and self._stop is not None:
            self._loop.call_soon_threadsafe(self._stop.set)
        if self._thread is not None:
            self._thread.join(30)


class ProdtoolsClient:
    """call(server, tool, **args) -> dict; server is "write" or "read"."""

    def __init__(self, root: Optional[str] = None):
        self.root = root or prodtools_root()
        self._servers: Dict[str, _Server] = {}
        self._lock = threading.Lock()

    def _server(self, server: str) -> _Server:
        if server not in SCRIPTS:
            raise ValueError(f"server must be one of {sorted(SCRIPTS)}, got {server!r}")
        with self._lock:
            if server not in self._servers:
                s = _Server(os.path.join(self.root, "mcp", "scripts", SCRIPTS[server]), server)
                s.start()
                self._servers[server] = s
            return self._servers[server]

    def call(self, server: str, tool: str, **args) -> Dict:
        return self._server(server).call(tool, args)

    def close(self) -> None:
        with self._lock:
            for s in self._servers.values():
                s.close()
            self._servers.clear()
