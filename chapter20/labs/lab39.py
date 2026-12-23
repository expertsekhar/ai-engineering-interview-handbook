import asyncio
from collections import Counter

class Transient(Exception):
    pass

class Service:
    def __init__(self, capacity=2):
        self.slots = asyncio.Semaphore(capacity)
        self.metrics = Counter()
        self.running = self.peak = 0

    async def primary(self, mode):
        if mode == "slow":
            await asyncio.sleep(2)
        if mode == "unavailable":
            raise Transient()
        await asyncio.sleep(.01)
        return "primary"

    async def serve(self, mode, read_only=True):
        self.metrics["requests"] += 1
        try:
            # Total deadline includes queue, retry and fallback.
            async with asyncio.timeout(.5):
                async with self.slots:
                    self.running += 1
                    self.peak = max(self.peak, self.running)
                    try:
                        for attempt in range(2):
                            self.metrics["attempts"] += 1
                            try:
                                async with asyncio.timeout(.06):
                                    return await self.primary(mode)
                            except (Transient, TimeoutError):
                                if not read_only:
                                    raise
                                if attempt == 0:
                                    await asyncio.sleep(.01)
                        # Same authorized read scope, local fixture.
                        self.metrics["fallback"] += 1
                        await asyncio.sleep(.01)
                        return "fallback"
                    finally:
                        self.running -= 1
        except (Transient, TimeoutError):
            self.metrics["failed"] += 1
            return "unavailable"

async def main():
    svc = Service()
    cases = [("ok", True), ("unavailable", True),
             ("slow", True), ("unavailable", False)]
    results = await asyncio.gather(
        *(svc.serve(mode, read) for mode, read in cases))
    print("Results:", results)
    print("Peak concurrency:", svc.peak)
    print("Metrics:", dict(svc.metrics))
    assert results == ["primary", "fallback", "fallback",
                       "unavailable"]
    assert svc.peak == 2 and svc.running == 0
    assert svc.metrics == Counter(
        requests=4, attempts=6, fallback=2, failed=1)

asyncio.run(main())
