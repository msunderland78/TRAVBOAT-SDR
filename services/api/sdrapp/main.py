import asyncio
from collections import defaultdict, deque
from contextlib import asynccontextmanager
import hashlib
import json
import secrets
import time
from urllib.parse import urlsplit

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, text
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import __version__
from .catalog import BY_ID, MODULES, LIVE_VOICE_MODULES, PreferencesInput, PresetInput, ReceiverCommand
from .config import Settings
from .db import Store, User, LoginSession, Preset, Preference
from .receiver_status import receiver_status
from .radio_client import RadioClient, RadioUnavailable, AudioHub


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def create_app(settings: Settings | None = None):
    settings = settings or Settings.from_env()
    store = Store(settings.data_dir)
    started = time.monotonic()
    hasher = PasswordHasher()
    dummy_hash = hasher.hash(secrets.token_urlsafe(32))
    attempts = defaultdict(deque)
    audio_clients = set()
    password_slots = asyncio.Semaphore(2)

    radio = RadioClient(settings.radio_socket)
    live_audio = AudioHub(settings.radio_socket)

    @asynccontextmanager
    async def lifespan(app):
        store.migrate()
        store.prune_sessions()
        heartbeat = asyncio.create_task(radio.heartbeat())
        try:
            yield
        finally:
            heartbeat.cancel()
            await asyncio.gather(heartbeat, return_exceptions=True)
            await live_audio.close()
            store.engine.dispose()

    app = FastAPI(
        title="TRAVBOAT SDR",
        version=__version__,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.store = store
    app.state.settings = settings
    app.state.radio = radio
    app.state.live_audio = live_audio
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[urlsplit(settings.origin).hostname, "127.0.0.1", "localhost"],
    )
    templates = Jinja2Templates(directory=settings.root / "web/templates")
    app.mount("/static", StaticFiles(directory=settings.root / "web/static"), name="static")

    def identity(token):
        if not token or len(token) > 150:
            return None
        with store.session() as db:
            row = db.get(LoginSession, digest(token))
            if not row or row.expires <= int(time.time()):
                return None
            user = db.get(User, row.user_id)
            if not user:
                return None
            return {"id": user.id, "username": user.username, "role": user.role, "csrf": row.csrf}

    def require_user(request):
        user = identity(request.cookies.get(settings.cookie))
        if not user:
            raise HTTPException(401, "Sign in to continue")
        return user

    def require_origin(request):
        if request.headers.get("origin") != settings.origin:
            raise HTTPException(403, "Origin rejected")

    def require_write(request):
        user = require_user(request)
        require_origin(request)
        if not secrets.compare_digest(request.headers.get("x-csrf-token", ""), user["csrf"]):
            raise HTTPException(403, "Refresh the page before trying again")
        return user

    def status():
        inventory = None
        if settings.inventory:
            try:
                candidate = json.loads(settings.inventory.read_text())
                if isinstance(candidate.get("observed_at"), (float, int)) and isinstance(
                    candidate.get("usb"), list
                ):
                    inventory = candidate
            except OSError, ValueError, TypeError:
                pass
        age = max(0, time.time() - inventory["observed_at"]) if inventory else None
        return {
            "version": __version__,
            "host": "BOATPI5",
            "observed_at": time.time(),
            "uptime_seconds": round(time.monotonic() - started),
            "receiver": receiver_status(settings.radio_status, settings.receiver_access),
            "inventory": inventory,
            "inventory_age_seconds": age,
            "inventory_stale": age is None or age > 90,
            "vhf_available": settings.radio_socket is not None,
            "live_audio_listeners": len(live_audio.clients),
            "exports_enabled": False,
            "gps": {"state": "unavailable", "source": None},
            "audio_test_available": bool(settings.audio_file and settings.audio_file.is_file()),
            "modules": [
                {
                    "id": m.id,
                    "implementation": m.implementation,
                    "runtime": "available" if m.id == "home" or (m.id in LIVE_VOICE_MODULES and settings.radio_socket) else "not_configured",
                }
                for m in MODULES
            ],
        }

    def preset_dict(p):
        return {
            "id": p.id,
            "module": p.module,
            "name": p.name,
            "frequency_hz": p.frequency_hz,
            "mode": p.mode,
        }

    def context(request, user, module):
        with store.session() as db:
            saved = [
                preset_dict(p)
                for p in db.scalars(
                    select(Preset)
                    .where(Preset.user_id == user["id"], Preset.module == module.id)
                    .order_by(Preset.id)
                )
            ]
            pref = db.scalar(select(Preference).where(Preference.user_id == user["id"]))
            preferences = (
                {"units": pref.units, "preferred_module": pref.preferred_module}
                if pref
                else {"units": "nautical", "preferred_module": "home"}
            )
        return {
            "request": request,
            "user": user,
            "module": module,
            "modules": MODULES,
            "saved": saved,
            "preferences": preferences,
            "status": status(),
            "version": __version__,
            "vhf_available": settings.radio_socket is not None,
        }

    @app.middleware("http")
    async def security_headers(request, call_next):
        length = request.headers.get("content-length", "0")
        if not length.isdecimal() or int(length) > 16384:
            return JSONResponse({"detail": "Request is too large"}, status_code=413)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; media-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        )
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if not request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(HTTPException)
    async def handle_http(request, error):
        if request.url.path == "/login":
            return login_form(request, error=str(error.detail), status_code=error.status_code)
        if error.status_code == 401 and not request.url.path.startswith("/api/"):
            return RedirectResponse("/login", status_code=303)
        return JSONResponse({"detail": error.detail}, status_code=error.status_code)

    @app.get("/healthz")
    def health():
        with store.session() as db:
            db.execute(text("SELECT 1"))
        return {"status": "ok", "version": __version__}

    def login_form(request, *, error="", status_code=200):
        nonce = secrets.token_urlsafe(32)
        response = templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"nonce": nonce, "error": error, "version": __version__},
            status_code=status_code,
        )
        response.set_cookie(
            "sdr_login",
            nonce,
            secure=settings.secure,
            httponly=True,
            samesite="strict",
            max_age=600,
        )
        return response

    @app.get("/login", response_class=HTMLResponse)
    def login_page(request: Request):
        if identity(request.cookies.get(settings.cookie)):
            return RedirectResponse("/", status_code=303)
        return login_form(request)

    @app.post("/login")
    async def login(request: Request):
        require_origin(request)
        form = await request.form()
        nonce = str(form.get("nonce", ""))
        if not nonce or not secrets.compare_digest(nonce, request.cookies.get("sdr_login", "")):
            raise HTTPException(403, "Your sign-in page expired. Please enter your details again.")
        username, password = str(form.get("username", "")), str(form.get("password", ""))
        if len(username) > 64 or len(password) > 256:
            raise HTTPException(400, "Invalid credentials")
        key = (request.client.host, username)
        now = time.time()
        if len(attempts) > 4096:
            attempts.clear()
        queue = attempts[key]
        while queue and queue[0] < now - 600:
            queue.popleft()
        if len(queue) >= 8:
            raise HTTPException(429, "Too many sign-in attempts. Try again in ten minutes.")
        queue.append(now)
        with store.session() as db:
            user = db.scalar(select(User).where(User.username == username))
            password_hash = user.password_hash if user else dummy_hash
        try:
            async with password_slots:
                await asyncio.to_thread(hasher.verify, password_hash, password)
            valid = user is not None
        except VerificationError:
            valid = False
        if not valid:
            return login_form(
                request,
                error="Username or password was not recognized.",
                status_code=401,
            )
        token = secrets.token_urlsafe(48)
        with store.session() as db:
            db.add(
                LoginSession(
                    token_hash=digest(token),
                    user_id=user.id,
                    csrf=secrets.token_urlsafe(32),
                    expires=int(now + settings.session_hours * 3600),
                )
            )
            pref = db.scalar(select(Preference).where(Preference.user_id == user.id))
            destination = (
                pref.preferred_module if pref and pref.preferred_module in BY_ID else "home"
            )
        attempts.pop(key, None)
        response = RedirectResponse(
            "/" if destination == "home" else "/" + destination, status_code=303
        )
        response.set_cookie(
            settings.cookie,
            token,
            secure=settings.secure,
            httponly=True,
            samesite="strict",
            max_age=settings.session_hours * 3600,
        )
        response.delete_cookie(
            "sdr_login", secure=settings.secure, httponly=True, samesite="strict"
        )
        return response

    @app.post("/api/v1/logout")
    def logout(request: Request):
        require_write(request)
        with store.session() as db:
            row = db.get(LoginSession, digest(request.cookies[settings.cookie]))
            if row:
                db.delete(row)
        response = JSONResponse({"ok": True})
        response.delete_cookie(
            settings.cookie, secure=settings.secure, httponly=True, samesite="strict"
        )
        return response

    @app.get("/api/v1/state")
    def state(request: Request):
        require_user(request)
        return status()

    @app.get("/api/v1/modules")
    def modules(request: Request):
        require_user(request)
        return [m.model_dump() for m in MODULES]

    @app.get("/api/v1/presets")
    def get_presets(request: Request, module: str):
        user = require_user(request)
        with store.session() as db:
            return [
                preset_dict(p)
                for p in db.scalars(
                    select(Preset)
                    .where(Preset.user_id == user["id"], Preset.module == module)
                    .order_by(Preset.id)
                )
            ]

    @app.post("/api/v1/presets", status_code=201)
    def save_preset(body: PresetInput, request: Request):
        user = require_write(request)
        module = BY_ID.get(body.module)
        if not module or not module.mode or not module.low <= body.frequency_hz <= module.high:
            raise HTTPException(422, "Frequency is outside this reference band")
        if body.mode not in (
            {"USB", "LSB", "AM", "CW"} if module.id == "ham-hf" else {module.mode}
        ):
            raise HTTPException(422, "Mode does not match this section")
        if not body.name.strip():
            raise HTTPException(422, "Enter a preset name")
        with store.session() as db:
            if db.query(Preset).filter_by(user_id=user["id"]).count() >= 100:
                raise HTTPException(409, "The 100-preset limit has been reached")
            preset = Preset(user_id=user["id"], **body.model_dump())
            preset.name = preset.name.strip()
            db.add(preset)
            db.flush()
            return preset_dict(preset)

    @app.delete("/api/v1/presets/{preset_id}")
    def delete_preset(preset_id: int, request: Request):
        user = require_write(request)
        with store.session() as db:
            row = db.get(Preset, preset_id)
            if not row or row.user_id != user["id"]:
                raise HTTPException(404, "Preset not found")
            db.delete(row)
        return {"ok": True}

    @app.post("/api/v1/preferences")
    def preferences(body: PreferencesInput, request: Request):
        user = require_write(request)
        if body.preferred_module not in BY_ID:
            raise HTTPException(422, "Unknown section")
        with store.session() as db:
            row = db.scalar(select(Preference).where(Preference.user_id == user["id"]))
            if row is None:
                row = Preference(user_id=user["id"])
                db.add(row)
            row.units, row.preferred_module = body.units, body.preferred_module
        return body

    @app.post("/api/v1/receiver/commands")
    async def command(body: ReceiverCommand, request: Request):
        user = require_write(request)
        if user["role"] not in {"operator", "admin"}:
            raise HTTPException(403, "Operator access is required")
        if body.module not in BY_ID:
            raise HTTPException(422, "Unknown section")
        if not settings.radio_socket or body.module not in LIVE_VOICE_MODULES or body.action not in {"tune", "scan", "seek", "compare", "stop", "settings", "resume", "gain_sweep", "record", "record_stop"}:
            raise HTTPException(501, "Live receiver control is under construction. No radio command was executed.")
        if not 8 <= len(body.client_id) <= 80:
            raise HTTPException(422, "Missing browser controller identity")
        payload = {**body.model_dump(), "kind":"command", "sent_at":time.time(),
                   "controller":digest(request.cookies[settings.cookie]+"|"+body.client_id),
                   "operator":user["username"]}
        try:
            result = await radio.request(payload)
        except RadioUnavailable as error:
            raise HTTPException(503, str(error)) from error
        if not result.get("ok"):
            raise HTTPException(result.get("status", 503), result.get("detail", "Receiver command failed"))
        return result

    @app.get("/api/v1/jobs")
    def jobs(request: Request):
        require_user(request)
        return {
            "available": False,
            "jobs": [],
            "reason": "Offline decoder integration is not enabled.",
        }

    @app.get("/api/v1/audio/live.mp3")
    async def live_stream(request: Request, boot_id: str, epoch: int):
        require_user(request)
        current = status()["receiver"]
        if not settings.radio_socket or current.get("boot_id") != boot_id or current.get("epoch") != epoch or current["state"] not in {"receiving", "holding"}:
            raise HTTPException(409, "No listening stream for this receiver epoch")
        try:
            client = await live_audio.subscribe((boot_id, epoch))
        except RadioUnavailable as error:
            raise HTTPException(429, str(error)) from error

        async def stream():
            try:
                while identity(request.cookies.get(settings.cookie)):
                    if await request.is_disconnected():
                        break
                    try:
                        data = await asyncio.wait_for(client.get(), 7)
                    except TimeoutError:
                        break
                    if data is None:
                        break
                    yield data
            finally:
                await live_audio.unsubscribe(client)

        return StreamingResponse(stream(), media_type="audio/mpeg", headers={
            "Cache-Control":"no-store", "X-Accel-Buffering":"no", "X-Audio-Origin":"live-receiver", "X-Audio-Epoch":str(epoch)})

    @app.get("/api/v1/audio/diagnostic.mp3")
    async def diagnostic(request: Request):
        require_user(request)
        if not settings.audio_file or not settings.audio_file.is_file():
            raise HTTPException(503, "Audio diagnostic fixture is unavailable")
        if len(audio_clients) >= 4:
            raise HTTPException(429, "Four diagnostic listeners are already connected")
        client_id = secrets.token_hex(8)
        audio_clients.add(client_id)
        data = settings.audio_file.read_bytes()

        async def stream():
            try:
                # One pre-encoded fixture, paced at 64 kbit/s; no radio or per-client encoder.
                for offset in range(0, len(data), 4096):
                    if await request.is_disconnected() or not identity(
                        request.cookies.get(settings.cookie)
                    ):
                        break
                    yield data[offset : offset + 4096]
                    await asyncio.sleep(0.512)
            finally:
                audio_clients.discard(client_id)

        return StreamingResponse(
            stream(),
            media_type="audio/mpeg",
            headers={
                "Content-Length": str(len(data)),
                "X-Accel-Buffering": "no",
                "X-Audio-Origin": "synthetic-test",
            },
        )

    @app.websocket("/api/v1/events")
    async def events(websocket: WebSocket):
        token = websocket.cookies.get(settings.cookie)
        if websocket.headers.get("origin") != settings.origin or not identity(token):
            await websocket.close(code=1008)
            return
        await websocket.accept()
        try:
            while identity(token):
                await websocket.send_json({"type": "snapshot", "state": status()})
                await asyncio.sleep(1)
            await websocket.close(code=1008)
        except WebSocketDisconnect, RuntimeError:
            pass

    @app.get("/", response_class=HTMLResponse)
    @app.get("/{module_id}", response_class=HTMLResponse)
    def page(request: Request, module_id: str = "home"):
        user = require_user(request)
        module = BY_ID.get(module_id)
        if module is None:
            raise HTTPException(404, "Section not found")
        name = "page.html" if request.headers.get("x-sdr-fragment") == "1" else "shell.html"
        return templates.TemplateResponse(
            request=request, name=name, context=context(request, user, module)
        )

    return app
