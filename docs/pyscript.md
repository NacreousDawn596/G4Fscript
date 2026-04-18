# PyScript compatibility

`g4fscript` can run inside PyScript when PyScript is using the Pyodide interpreter. Pyodide includes browser-compatible builds of the core HTTP and crypto packages that the `g4f` import package needs, and the `g4fscript[pyscript]` extra adds the browser HTTP patch used by older Pyodide/PyScript combinations.

## Install in a PyScript page

```json
{
  "interpreter": "0.29.0",
  "packages": ["g4fscript[pyscript]"]
}
```

For local development from this repository, build a wheel and serve it from the same origin as the page, then point the PyScript `packages` list at that wheel URL.

```json
{
  "interpreter": "0.29.0",
  "packages": ["./dist/g4fscript-0.0.0-py3-none-any.whl"]
}
```

The package is installed as `g4fscript`, but imports intentionally remain `g4f` for compatibility with upstream examples.

## Full example

Open [etc/examples/pyscript_browser_fetch.html](../etc/examples/pyscript_browser_fetch.html) for a complete browser chat page using `AsyncClient` and `BrowserFetch`.

## Browser-friendly provider

Use `BrowserFetch` for CORS-enabled OpenAI-compatible APIs. It uses PyScript's browser fetch bridge instead of desktop networking helpers.

```python
from g4f.client import AsyncClient
from g4f.Provider import BrowserFetch

client = AsyncClient(
    provider=BrowserFetch,
    api_key="sk-...",
    base_url="https://api.openai.com/v1",
)

response = await client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Say hello from PyScript"}],
)

print(response.choices[0].message.content)
```

For a local OpenAI-compatible endpoint that does not require authentication, pass `allow_unauthenticated=True` to the completion call.

## What works

- Importing and using the async client under PyScript/Pyodide.
- Pure Python helpers, message formatting, model/provider lookup, and response shaping.
- Browser HTTP through `BrowserFetch` when the remote API allows CORS.
- Pyodide-supported dependencies such as `requests`, `aiohttp`, `brotli`, and `pycryptodome`.

## Browser limits

- Browser CORS rules still apply. `g4f` cannot make a blocked API response readable from PyScript.
- Proxies, custom certificate handling, local browser automation, and OS browser cookie extraction are desktop features and are skipped for Emscripten installs.
- Streaming chat completions are not exposed by `BrowserFetch` yet. Use non-streaming completions in PyScript.
- CLI, GUI, local model backends, MCP server, and API server entry points are not browser targets.
- MicroPython mode is not supported for the package install path because it does not install PyPI packages the same way Pyodide does.

See the official PyScript configuration docs for `packages` and `interpreter` options: https://docs.pyscript.net/latest/user-guide/configuration/
