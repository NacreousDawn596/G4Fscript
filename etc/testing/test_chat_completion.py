import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

import g4fscript, asyncio

print("create:", end=" ", flush=True)
for response in g4fscript.ChatCompletion.create(
    model=g4fscript.models.default,
    #provider=g4fscript.Provider.Bing,
    messages=[{"role": "user", "content": "write a poem about a tree"}],
    stream=True
):
    print(response, end="", flush=True)
print()

async def run_async():
    response = await g4fscript.ChatCompletion.create_async(
        model=g4fscript.models.default,
        #provider=g4fscript.Provider.Bing,
        messages=[{"role": "user", "content": "hello!"}],
    )
    print("create_async:", response)

asyncio.run(run_async())
