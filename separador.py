#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Servidor local para separar guitarra y bajo con Demucs."""
import http.server
import importlib.util
import json
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import uuid

PORT = 8765
MODEL = "htdemucs_6s"
MAX_BYTES = 600 * 1024 * 1024
BASE = os.path.join(tempfile.gettempdir(), "mp3chart-separador")
JOBS = {}
LOCK = threading.Lock()


def backend():
    return "demucs" if importlib.util.find_spec("demucs") is not None else None


def set_job(job, **kw):
    with LOCK:
        job.update(kw)


def worker(job):
    try:
        work = os.path.join(job["dir"], "demucs")
        cmd = [sys.executable, "-m", "demucs", "-n", MODEL, "-o", work, job["src"]]
        subprocess.run(cmd, check=True)
        folder = os.path.join(work, MODEL, os.path.splitext(os.path.basename(job["src"]))[0])
        for name in ("guitar.wav", "bass.wav"):
            src = os.path.join(folder, name)
            if not os.path.exists(src):
                raise RuntimeError("Demucs no produjo " + name)
            shutil.move(src, os.path.join(job["dir"], name))
        set_job(job, state="done", progress=1.0)
    except Exception as exc:
        set_job(job, state="error", error=str(exc))
    finally:
        try:
            os.remove(job["src"])
        except OSError:
            pass


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_json(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "null")
        self.send_header("Access-Control-Allow-Headers", "X-Filename, X-Mp3chart, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "null")
        self.send_header("Access-Control-Allow-Headers", "X-Filename, X-Mp3chart, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/ping":
            return self.send_json(200, {"ok": True, "version": 1, "backend": backend(), "model": MODEL})
        if path.startswith("/status/"):
            jid = path.split("/")[-1]
            with LOCK:
                job = JOBS.get(jid)
            if not job:
                return self.send_json(404, {"error": "trabajo desconocido"})
            return self.send_json(200, {"state": job["state"], "progress": job.get("progress", 0), "error": job.get("error")})
        self.send_json(404, {"error": "no encontrado"})

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/separate" or self.headers.get("X-Mp3chart") != "1":
            return self.send_json(400, {"error": "peticion no valida"})
        if backend() is None:
            return self.send_json(503, {"error": "Falta instalar Demucs."})
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > MAX_BYTES:
            return self.send_json(413, {"error": "archivo vacio o demasiado grande"})
        jid = uuid.uuid4().hex
        directory = os.path.join(BASE, jid)
        os.makedirs(directory, exist_ok=True)
        src = os.path.join(directory, "input.mp3")
        with open(src, "wb") as fh:
            fh.write(self.rfile.read(n))
        job = {"state": "running", "progress": 0.0, "dir": directory, "src": src, "t0": time.time()}
        with LOCK:
            JOBS[jid] = job
        threading.Thread(target=worker, args=(job,), daemon=True).start()
        self.send_json(200, {"id": jid})

    def do_DELETE(self):
        jid = urllib.parse.urlparse(self.path).path.split("/")[-1]
        with LOCK:
            job = JOBS.pop(jid, None)
        if job:
            shutil.rmtree(job["dir"], ignore_errors=True)
        self.send_json(200, {"ok": True})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    os.makedirs(BASE, exist_ok=True)
    Server(("127.0.0.1", PORT), Handler).serve_forever()
