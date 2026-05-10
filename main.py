# from pathlib import Path
# import json

# data_dir = Path("output/reports")
# summary = {"alice": 100, "bob": 200}
# # create directory if it doesn't exist
# data_dir.mkdir(parents=True, exist_ok=True)
# out = data_dir / "summary.json"
# with open(out, "w") as f:
#     json.dump(summary, f, indent=2)
import asyncio


async def slow():
    print("running")
    await asyncio.sleep(1)
    return 42


x = slow()
print(type(x).__name__)
print("after call")
