import asyncio
from gameutil.async_fetch import fetch_all_sequentially
import time
from gameutil.async_fetch import fetch_all


async def main():
    urls = ["https://httpbin.org/delay/1"] * 5

    start = time.perf_counter()
    await fetch_all(urls)
    print(f"fetch_all time: {time.perf_counter() - start:.3f}s")

    start = time.perf_counter()
    await fetch_all_sequentially(urls)
    print(f"fetch_all_sequentially time:  {time.perf_counter() - start:.3f}s")


if __name__ == "__main__":
    asyncio.run(main())
