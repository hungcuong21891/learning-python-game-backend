import asyncio
import httpx


async def fetch_all(urls: list[str]) -> list[int]:
    async with httpx.AsyncClient() as client:
        response = await asyncio.gather(*[client.get(url) for url in urls])
        return [resp.status_code for resp in response]


async def fetch_all_sequentially(urls: list[str]) -> list[int]:
    rtValue = []
    async with httpx.AsyncClient() as client:
        for url in urls:
            response = await client.get(url)
            rtValue.append(response.status_code)
    return rtValue
