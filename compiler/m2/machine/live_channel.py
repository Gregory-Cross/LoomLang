"""One live channel per child. The parent owns both ends until spawn."""
import ctypes as C
from ctypes import wintypes as W
import hashlib
import _winapi
import msvcrt
import os
import secrets
import threading
import time

BOUND = 4096
CAPACITY = 8192
kernel = C.WinDLL("kernel32", use_last_error=True)
create_pipe = kernel.CreatePipe
create_pipe.argtypes = (C.POINTER(W.HANDLE), C.POINTER(W.HANDLE), C.c_void_p, W.DWORD)
create_pipe.restype = W.BOOL


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Channel:
    def __init__(self):
        self.challenge = secrets.token_hex(16)
        self.reader = self.writer = self.thread = None
        self.prefix = bytearray()
        self.hash = hashlib.sha256()
        self.total = 0
        self.eof_at = self.exited_at = self.deadline = None
        self.started = self.killed = self.early = False
        self.line = threading.Event()
        self.error = None

    def open(self, env):
        r, w = W.HANDLE(), W.HANDLE()
        if not create_pipe(C.byref(r), C.byref(w), None, CAPACITY):
            raise C.WinError(C.get_last_error())
        self.writer = w.value
        try:
            self.reader = msvcrt.open_osfhandle(r.value, os.O_BINARY | os.O_RDONLY)
        except BaseException:
            _winapi.CloseHandle(r.value)
            raise
        env.update(LOOM_M2_LIVE=str(self.writer), LOOM_M2_CHALLENGE=self.challenge)
        os.set_handle_inheritable(self.writer, True)
        return self.writer

    def sent(self):
        if self.writer is not None:
            _winapi.CloseHandle(self.writer)
            self.writer = None

    def _drain(self, early):
        self.started = True
        try:
            if early:
                os.close(self.reader)
                self.reader = None
                self.early = True
                return
            while True:
                data = os.read(self.reader, 8192)
                if not data:
                    self.eof_at = time.monotonic()
                    return
                self.total += len(data)
                self.hash.update(data)
                self.prefix.extend(data[:BOUND - len(self.prefix)])
                if b"\n" in data:
                    self.line.set()
        except OSError as exc:
            self.error = str(exc)

    def start(self, early=False):
        self.thread = threading.Thread(target=self._drain, args=(early,), daemon=True)
        self.thread.start()

    def observed_exit(self):
        if self.exited_at is None:
            self.exited_at = time.monotonic()

    def finish(self, result):
        self.sent()
        if self.thread is not None and self.thread.ident is not None:
            self.thread.join(max(0, self.deadline - time.monotonic()))
            # A killed child still needs to be reaped and drained. The EOF
            # timestamp remains authoritative even during this grace period.
            if self.thread.is_alive():
                self.thread.join(1)
            if self.thread.is_alive():
                self.error = "live reader did not stop"
        if self.reader is not None:
            self.early |= self.exited_at is None and self.deadline is not None
            os.close(self.reader)
            self.reader = None
        code = result.get("terminal_exit")
        launched = self.deadline is not None
        complete = (launched and self.error is None and "process" in result and code is not None
                    and all(result.get(k, {}).get("final") and not result[k]["capped"]
                            and not result[k]["error"] for k in ("stdout", "stderr")))
        result["live"] = dict(hex=self.prefix.hex(), sha256=self.hash.hexdigest(),
                              bytes=self.total, capacity=CAPACITY, error=self.error)
        result["exit_sha256"] = sha(str(code).encode("ascii")) if code is not None else None
        result["capture"] = dict(
            launched=launched, challenge=self.challenge, drainer_ran=self.started,
            early_close=self.early, live_bytes=self.total, overflow=self.total > BOUND,
            eof=self.eof_at is not None,
            eof_before_deadline=self.eof_at is not None and self.eof_at < self.deadline,
            exited_before_deadline=self.exited_at is not None and self.exited_at < self.deadline,
            killed=self.killed, exit=code, digests_ok=bool(complete))
