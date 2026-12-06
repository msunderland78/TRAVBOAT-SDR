"""Private Unix-socket adapter; never opens USB or exposes a host command."""

import asyncio
import json
import uuid


class RadioUnavailable(Exception):
    pass


class RadioClient:
    def __init__(self, path):
        self.path = path
        self.instance = str(uuid.uuid4())

    async def request(self, payload):
        if self.path is None:
            raise RadioUnavailable("Receiver control is not configured")
        writer = None
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_unix_connection(str(self.path), limit=8192), 2
            )
            writer.write(json.dumps(payload).encode() + b"\n")
            await writer.drain()
            response = await asyncio.wait_for(reader.readline(), 6)
            return json.loads(response)
        except (OSError, TimeoutError, ValueError) as error:
            raise RadioUnavailable(
                "Receiver service is unavailable; refresh its state before retrying."
            ) from error
        finally:
            if writer:
                writer.close()
                try:
                    await writer.wait_closed()
                except OSError:
                    pass

    async def heartbeat(self):
        while True:
            if self.path:
                try:
                    await self.request({"kind": "heartbeat", "instance": self.instance})
                except RadioUnavailable:
                    pass
            await asyncio.sleep(2)


class AudioHub:
    """Encode one PCM stream per epoch, then share it with at most four clients."""

    def __init__(self, path):
        self.path = path
        self.key = None
        self.worker = None
        self.clients = set()
        self.lock = asyncio.Lock()
        self.last_error = None

    async def subscribe(self, key):
        async with self.lock:
            if len(self.clients) >= 4:
                raise RadioUnavailable("Four live listeners are already connected")
            if key != self.key or self.worker is None or self.worker.done():
                await self.close()
                self.key = key
                self.worker = asyncio.create_task(self.encode(key))
            client = asyncio.Queue(maxsize=8)
            self.clients.add(client)
            return client

    def finish_clients(self):
        for client in self.clients:
            while not client.empty():
                client.get_nowait()
            client.put_nowait(None)
        self.clients.clear()

    async def close(self):
        if self.worker:
            self.worker.cancel()
            await asyncio.gather(self.worker, return_exceptions=True)
            self.worker = None
        self.finish_clients()
        self.key = None

    async def unsubscribe(self, client):
        async with self.lock:
            self.clients.discard(client)
            if not self.clients:
                await self.close()

    async def encode(self, key):
        writer = process = feeder = None
        try:
            reader, writer = await asyncio.wait_for(asyncio.open_unix_connection(str(self.path)), 2)
            writer.write(
                json.dumps({"kind": "audio", "boot_id": key[0], "epoch": key[1]}).encode() + b"\n"
            )
            await writer.drain()
            header = json.loads(await asyncio.wait_for(reader.readline(), 3))
            if not header.get("ok"):
                return
            process = await asyncio.create_subprocess_exec(
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-nostdin",
                "-threads",
                "1",
                "-probesize",
                "32",
                "-analyzeduration",
                "0",
                "-f",
                "s16le",
                "-ar",
                "24000",
                "-ac",
                "1",
                "-i",
                "pipe:0",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "64k",
                "-write_xing",
                "0",
                "-id3v2_version",
                "0",
                "-flush_packets",
                "1",
                "-f",
                "mp3",
                "pipe:1",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )

            async def feed():
                try:
                    while data := await asyncio.wait_for(reader.read(4096), 4):
                        process.stdin.write(data)
                        await asyncio.wait_for(process.stdin.drain(), 2)
                finally:
                    process.stdin.close()

            feeder = asyncio.create_task(feed())
            while data := await asyncio.wait_for(process.stdout.read(1024), 6):
                for client in list(self.clients):
                    if client.full():
                        while not client.empty():
                            client.get_nowait()
                        client.put_nowait(None)
                        self.clients.discard(client)
                    else:
                        client.put_nowait(data)
        except OSError, ValueError, TimeoutError, ConnectionError:
            self.last_error = "Live audio transport ended; reconnect to the current receiver task."
        finally:
            if feeder:
                feeder.cancel()
                await asyncio.gather(feeder, return_exceptions=True)
            if writer:
                writer.close()
            if process and process.returncode is None:
                process.terminate()
                try:
                    await asyncio.wait_for(process.wait(), 2)
                except TimeoutError:
                    process.kill()
                    await process.wait()
            self.finish_clients()
