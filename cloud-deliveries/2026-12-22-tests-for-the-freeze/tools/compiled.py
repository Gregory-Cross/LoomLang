"""Compiled programs of edition 3 on Linux. The emitter, the bundle and the C text of the tree given are used as they are; only the compiler (this
machine's gcc), two header stand-ins (include/, from the branch review-of-stops-and-refusals) and the start of the child are replaced.
Compiled(tree, folder).answers(raw, observers) -> {observer: (exit, stdout, message)}, or "waits: rules" when the program isn't compiled yet.
A refusal by the reader in front counts as a refusal, as the evaluator's does: exit 2 and no record."""
import json, os, secrets, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def child(program, wire, whole=False):
    r1, w1 = os.pipe(); r2, w2 = os.pipe()
    env = dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE=secrets.token_hex(16))
    with subprocess.Popen([str(program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, pass_fds=(w1, w2)) as p:
        os.close(w1); os.close(w2)
        with os.fdopen(r1, "rb") as f: f.read(2)
        try: out, err = p.communicate(wire, timeout=20)
        except subprocess.TimeoutExpired: p.kill(); out, err = p.communicate()
        except BrokenPipeError: p.wait(); out, err = b"", b""
        with os.fdopen(r2, "rb") as f: live = f.read()
    try: live = json.loads(live or b"{}")
    except ValueError: live = {"evidence": "broken"}
    return p.returncode, out, err.decode("utf-8", "replace"), live
class Compiled:
    def __init__(self, tree, folder):
        m2 = Path(tree) / "compiler/m2"; sys.path[:0] = [str(m2 / "development"), str(m2 / "machine"), str(m2)]
        import a1_offer, a1_emit
        a1_offer.pinned = lambda: True; a1_offer.TOOLS = ((Path(shutil.which("gcc")), None),); a1_offer.FLAGS = (*a1_offer.FLAGS, "-isystem", str(HERE / "include"))
        folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); self.emit, self.build = a1_emit, a1_offer.workshop(folder)[0]
    def answers(self, name, raw, observers):
        refused = lambda e: {o: (2, b"", "reader: %s" % e) for o in observers}
        try: d = json.loads(raw)
        except (ValueError, UnicodeDecodeError) as e: return refused(e)
        try: program = self.build(name, d, "production", [])
        except SystemExit as e: return {o: (9, b"", "did not compile: %s" % str(e)[-300:]) for o in observers}
        except Exception as e:
            if "rules not supported" in str(e):
                try:                                              # the document may be refused before its rules matter
                    for o in observers: self.emit.prepare(raw, o)
                except Exception as x: return refused(x) if "rules not supported" not in str(x) else "waits: rules"
                return "waits: rules"
            return refused("%s: %s" % (type(e).__name__, e))
        got = {}
        for o in observers:
            try: wire = self.emit.prepare(raw, o)[1]
            except Exception as e: got[o] = (2, b"", "reader: %s: %s" % (type(e).__name__, e)); continue
            code, out, err, live = child(program, wire)
            sound = code != 0 or (live.get("blocks_allocated") == live.get("blocks_freed") and live.get("owners_acquired") == live.get("owners_released") and live.get("evidence") == "ok")
            got[o] = (code if sound else 8, out, err.strip() if sound else "the live record doesn't close")
        return got
