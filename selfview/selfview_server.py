#!/usr/bin/env python3
"""Self view of the G1: serves the page and the robot's latest state.

    python3 selfview_server.py --demo                 # made-up walk in the hall centre, to try the page
    python3 selfview_server.py --replay run.jsonl     # replay a recorded state file (one JSON object per line, with "t" in seconds)
    python3 selfview_server.py                        # wait for a bridge that sends POST /state

State (JSON, hall map frame, metres, radians):
    {"t": 12.3, "x": -6.1, "y": 2.9, "yaw": 3.14, "z": 0.0,
     "joints": {"left_knee_joint": 0.4, ...}  or  "q": [29 motor angles in the G1 motor order],
     "people": [{"x": 1.0, "y": 2.0}], "path": [[x, y], ...], "goal": [x, y], "note": "text"}
Only x, y, yaw are needed. Without joints the page animates a walk from the measured speed.
Read-only towards the robot: this server never sends anything to it. Binds to localhost unless --host is given.
"""
import argparse, json, math, os, threading, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
HERE = os.path.dirname(os.path.abspath(__file__)); DIRS = [HERE, os.path.join(HERE, "..", "viewer")]
G1_MOTORS = [s + "_joint" for s in (
    "left_hip_pitch left_hip_roll left_hip_yaw left_knee left_ankle_pitch left_ankle_roll "
    "right_hip_pitch right_hip_roll right_hip_yaw right_knee right_ankle_pitch right_ankle_roll "
    "waist_yaw waist_roll waist_pitch "
    "left_shoulder_pitch left_shoulder_roll left_shoulder_yaw left_elbow left_wrist_roll left_wrist_pitch left_wrist_yaw "
    "right_shoulder_pitch right_shoulder_roll right_shoulder_yaw right_elbow right_wrist_roll right_wrist_pitch right_wrist_yaw").split()]
STATE = {"state": None, "at": 0.0, "source": "none"}; LOCK = threading.Lock()
def put(s, source):
    """Takes a whole state or a part of one (pose from one sender, joints from another) and merges it into the latest state."""
    if "q" in s and "joints" not in s: s["joints"] = dict(zip(G1_MOTORS, s.pop("q")))
    now = time.time()
    with LOCK:
        cur = dict(STATE["state"] or {}) if source == "bridge" else {}
        cur.update(s); STATE.update(state=cur, source=source)
        if "x" in s: STATE["at"] = now
        if "joints" in s: STATE["joints_at"] = now
def snapshot():
    with LOCK:
        s = dict(STATE["state"]) if STATE["state"] else None; now = time.time()
        if s and "joints" in s and now - STATE.get("joints_at", 0) > 1.0: s.pop("joints")        # stale joint angles are not shown as measured
        ok = s is not None and "x" in s
        return dict(state=s if ok else None, age=(now - STATE["at"]) if ok else None, source=STATE["source"])
class H(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        rel = path.split("?")[0].split("#")[0].lstrip("/") or "selfview.html"
        for d in DIRS:
            p = os.path.normpath(os.path.join(d, rel))
            if p.startswith(os.path.normpath(d)) and os.path.isfile(p): return p
        return os.path.join(HERE, "__missing__")
    def do_GET(self):
        if self.path.split("?")[0] == "/state":
            body = json.dumps(snapshot()).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().do_GET()
    def do_POST(self):
        if self.path != "/state": self.send_error(404); return
        try: put(json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)))), "bridge"); self.send_response(204)
        except Exception: self.send_response(400)
        self.end_headers()
    def log_message(self, *a): pass
def demo():
    wp = [(-8.0, 1.5), (-4.0, 1.5), (-4.0, 4.2), (-8.0, 4.2)]; v = 0.4; i = 0; x, y = wp[0]; yaw = 0.0; t0 = time.time(); stop_until = 0
    while True:
        dt = 0.05; time.sleep(dt); t = time.time() - t0; tx, ty = wp[(i + 1) % 4]; want = math.atan2(ty - y, tx - x); e = (want - yaw + math.pi) % (2 * math.pi) - math.pi
        px = -6.0 + 3.5 * math.sin(t * 0.12); py = 3.0 + 2.2 * math.sin(t * 0.07 + 1.0); near = math.hypot(px - x, py - y) < 1.2      # a person wanders about
        if abs(e) > 0.15: yaw += max(-0.8 * dt, min(0.8 * dt, e))
        elif not near:
            x += v * dt * math.cos(yaw); y += v * dt * math.sin(yaw); yaw += 0.5 * e * dt
            if math.hypot(tx - x, ty - y) < 0.15: i += 1
        put(dict(t=round(t, 2), x=x, y=y, yaw=yaw, people=[dict(x=px, y=py)], path=[[x, y]] + [list(wp[(i + 1 + k) % 4]) for k in range(3)], goal=list(wp[(i + 1) % 4]),
                 note="waiting for a person" if near else "demo walk"), "demo")
def replay(path):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    while True:
        t0 = time.time(); r0 = rows[0].get("t", 0)
        for r in rows:
            w = (r.get("t", 0) - r0) - (time.time() - t0)
            if w > 0: time.sleep(w)
            put(dict(r), "replay")
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8791); ap.add_argument("--host", default="127.0.0.1"); ap.add_argument("--demo", action="store_true"); ap.add_argument("--replay")
    a = ap.parse_args()
    if a.demo: threading.Thread(target=demo, daemon=True).start()
    if a.replay: threading.Thread(target=replay, args=(a.replay,), daemon=True).start()
    print("self view on http://%s:%d" % (a.host, a.port), flush=True); ThreadingHTTPServer((a.host, a.port), H).serve_forever()
