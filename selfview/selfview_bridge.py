#!/usr/bin/env python3
"""Read-only bridge: robot state -> self view. Runs on the robot's control PC, next to the navigation stack.

It only LISTENS. It creates no publisher, no command client and no service call, so it cannot move the robot.

    python3 selfview_bridge.py pose   [--server http://127.0.0.1:8791] [--map-frame map] [--base-frame base_link] [--plan /plan]
                                      [--map-to-scene X Y YAW_DEG]
        ROS 2 (rclpy, tf2): the robot's pose from the transform map -> base_link (as the navigation front end publishes it),
        the current plan and its last point as the goal. Needs the navigation stack running. Run it where ROS 2 is sourced.
    python3 selfview_bridge.py joints [--server ...] [--iface enp58s0]
        Unitree SDK: the 29 motor angles from rt/lowstate. Needs only the robot switched on and the cable.
    python3 selfview_bridge.py selftest [--server ...]
        No robot: sends a made-up pose and joint angles, to check server and page.

Both senders can run at the same time; the server merges them. Each sends 20 times a second.
--map-to-scene: only if the navigation map is not in the twin's frame (scene_xy = R(yaw) * map_xy + (X, Y)). Default: same frame.
"""
import argparse, json, math, os, sys, time, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["pose", "joints", "selftest"]); ap.add_argument("--server", default="http://127.0.0.1:8791")
ap.add_argument("--map-frame", default="map"); ap.add_argument("--base-frame", default="base_link"); ap.add_argument("--plan", default="/plan")
ap.add_argument("--map-to-scene", type=float, nargs=3, default=[0.0, 0.0, 0.0], metavar=("X", "Y", "YAW_DEG")); ap.add_argument("--iface", default="enp58s0"); ap.add_argument("--rate", type=float, default=20.0)
a = ap.parse_args(); URL = a.server.rstrip("/") + "/state"; fails = [0]
def post(d):
    try:
        urllib.request.urlopen(urllib.request.Request(URL, data=json.dumps(d).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=0.5).read(); fails[0] = 0
    except Exception as e:
        fails[0] += 1
        if fails[0] in (1, 100) or fails[0] % 1000 == 0: print("cannot reach the self-view server at %s (%s)" % (URL, e), flush=True)
TX, TY, TYAW = a.map_to_scene[0], a.map_to_scene[1], math.radians(a.map_to_scene[2]); C, S_ = math.cos(TYAW), math.sin(TYAW)
def to_scene(x, y): return C * x - S_ * y + TX, S_ * x + C * y + TY

if a.mode == "pose":
    import rclpy
    from rclpy.node import Node
    from rclpy.time import Time
    from nav_msgs.msg import Path
    from tf2_ros import Buffer, TransformListener
    class B(Node):
        def __init__(self):
            super().__init__("selfview_bridge"); self.buf = Buffer(); self.tl = TransformListener(self.buf, self); self.path = None; self.path_at = 0.0; self.n = 0
            self.create_subscription(Path, a.plan, self.on_plan, 1); self.create_timer(1.0 / a.rate, self.tick)
        def on_plan(self, m):
            pts = [to_scene(p.pose.position.x, p.pose.position.y) for p in m.poses]; k = max(1, len(pts) // 80)
            self.path = [[round(x, 3), round(y, 3)] for x, y in pts[::k]] + ([[round(pts[-1][0], 3), round(pts[-1][1], 3)]] if pts else []); self.path_at = time.time()
        def tick(self):
            try: t = self.buf.lookup_transform(a.map_frame, a.base_frame, Time())
            except Exception:
                self.n += 1
                if self.n % int(a.rate * 5) == 1: print("no transform %s -> %s yet (is the navigation front end running?)" % (a.map_frame, a.base_frame), flush=True)
                return
            st = t.header.stamp.sec + t.header.stamp.nanosec * 1e-9; now = self.get_clock().now().nanoseconds * 1e-9
            if now - st > 1.0: return                                   # a stale transform is not sent as a live pose
            q = t.transform.rotation; yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)); x, y = to_scene(t.transform.translation.x, t.transform.translation.y)
            d = dict(t=round(st, 3), x=x, y=y, yaw=yaw + TYAW, z=0.0); fresh = self.path and time.time() - self.path_at < 5.0
            d["path"] = self.path if fresh else None; d["goal"] = self.path[-1] if fresh else None; post(d)
    rclpy.init(); n = B(); print("pose bridge: %s -> %s, plan %s, to %s" % (a.map_frame, a.base_frame, a.plan, URL), flush=True)
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
elif a.mode == "joints":
    sys.path.insert(0, os.path.expanduser("~/unitree_sdk2_python"))
    from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber          # subscriber only: no publisher, no client
    from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowState_
    last = {"q": None, "at": 0.0}
    def on_state(m): last["q"] = [round(float(m.motor_state[i].q), 4) for i in range(29)]; last["at"] = time.time()
    ChannelFactoryInitialize(0, a.iface); sub = ChannelSubscriber("rt/lowstate", LowState_); sub.Init(on_state, 10)
    print("joint bridge: rt/lowstate on %s, to %s" % (a.iface, URL), flush=True); warned = 0
    while True:
        time.sleep(1.0 / a.rate)
        if last["q"] is not None and time.time() - last["at"] < 0.5: post(dict(q=last["q"]))
        elif time.time() - warned > 5: warned = time.time(); print("no rt/lowstate (robot off, or wrong --iface?)", flush=True)
else:
    print("selftest: made-up pose and joints to %s" % URL, flush=True); t0 = time.time()
    while True:
        time.sleep(1.0 / a.rate); t = time.time() - t0; ph = 2 * math.pi * 0.8 * t; q = [0.0] * 29
        for o, sg in ((0, 1), (6, -1)):                                  # legs: hip pitch, knee, ankle pitch swing in opposite phase
            sw = math.sin(ph) * sg; q[o + 0] = -0.25 - 0.3 * sw; q[o + 3] = 0.5 + 0.4 * max(0, sw); q[o + 4] = -0.25
        q[15] = 0.3 * math.sin(ph); q[22] = -0.3 * math.sin(ph); q[18] = q[25] = 0.9; q[16] = 0.2; q[23] = -0.2        # arms swing, elbows bent
        x, y = to_scene(-8.0 + 0.3 * t % 4.0, 1.5); post(dict(t=round(t, 3), x=x, y=y, yaw=TYAW, note="bridge self-test (not the robot)", q=q))
