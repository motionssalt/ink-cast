"""Action library. Each action maps local time u (s), duration d and params to pose changes.
Angles: degrees, 0 = limb hangs down, positive = forward. Every action anticipates, acts, settles."""
import math

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(t):
    t = clamp(t); return t * t * (3 - 2 * t)

def back(t):
    """Ease out with overshoot."""
    t = clamp(t) - 1; return t * t * (2.7 * t + 1.7) + 1

def envelope(u, d, attack=.28, release=.35):
    """0 -> small dip (anticipation) -> 1 with overshoot -> settle -> 0."""
    ant = .12
    if u < 0 or u > d:
        return 0.0
    if u < ant:
        return -.12 * math.sin(math.pi * u / ant)
    if u > d - release:
        return 1 - ease((u - (d - release)) / release)
    return back((u - ant) / attack)

def mix(a, b, k):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k

def to(pose, k, **targets):
    for name, val in targets.items():
        pose[name] = mix(pose[name], val, k)

def idle(P, t, phase=0.0):
    b = math.sin((t + phase) * 2 * math.pi / 3.2)
    P["bob"] += b * 2.2
    P["arm_f"] = (P["arm_f"][0] + b * 1.5, P["arm_f"][1])
    P["arm_b"] = (P["arm_b"][0] - b * 1.5, P["arm_b"][1])
    P["head"] += math.sin((t + phase) * 1.3) * .8

LEG = 146.0
STRIDE = 2 * LEG * math.sin(math.radians(26))  # ground covered by one step

def gait(P, dist, run=False):
    """Walk or run cycle driven by distance travelled, so feet do not skate."""
    amp, stride = (42, STRIDE * 1.55) if run else (26, STRIDE)
    ph = dist / stride * math.pi
    s = math.sin(ph)
    lift = abs(math.cos(ph))
    P["leg_f"] = (amp * s, max(0, math.cos(ph)) * amp * 1.3)
    P["leg_b"] = (-amp * s, max(0, -math.cos(ph)) * amp * 1.3)
    P["arm_f"] = (-amp * .9 * s, 14 + (60 if run else 0))
    P["arm_b"] = (amp * .9 * s, 14 + (60 if run else 0))
    P["bob"] -= lift * (16 if run else 7)
    P["lean"] += 12 if run else 3

def act(name, P, u, d, a):
    k = envelope(u, d)
    if name == "point":
        to(P, k, arm_f=(96, -4), lean=6); P["grip"] = "point" if k > .6 else P["grip"]
    elif name == "wave":
        to(P, k, arm_f=(150, 28 + 26 * math.sin(u * 11)))
    elif name == "shock":
        to(P, k, arm_f=(70, 90), arm_b=(55, 95), lean=-14, head=-9); P["lift"] += 26 * math.sin(math.pi * clamp(u / .35))
    elif name == "laugh":
        to(P, k, arm_f=(30, 100), lean=-9, head=-10); P["bob"] += 6 * math.sin(u * 22) * max(k, 0)
    elif name == "cry":
        to(P, k, arm_f=(62, 122), arm_b=(58, 120), lean=14, head=16); P["bob"] += 3 * math.sin(u * 17) * max(k, 0)
    elif name == "slump":
        to(P, k, arm_f=(2, 2), arm_b=(0, 2), lean=16, head=18); P["bob"] += 10 * max(k, 0)
    elif name == "argue":
        s = math.sin(u * 8.5)
        to(P, k, arm_f=(62 + 22 * s, 55 - 25 * s), arm_b=(28 - 18 * s, 70), lean=10)
    elif name == "explain":
        to(P, k, arm_f=(38 + 8 * math.sin(u * 4.2), 66 + 10 * math.sin(u * 5.1)))
    elif name == "hold":
        to(P, ease(u / .25), arm_f=(48, 52)); P["hold"] = a.get("item", "envelope")
    elif name == "give":
        to(P, k, arm_f=(82, 8), lean=9); P["hold"] = a.get("item", "envelope") if u < d * .6 else None
    elif name == "search":
        to(P, k, arm_f=(34 + 30 * math.sin(u * 9), 62), arm_b=(30 - 30 * math.sin(u * 9), 66), lean=20, head=12)
    elif name == "nod":
        P["head"] += 11 * math.sin(math.pi * 2 * clamp(u / d) * 2) if u <= d else 0
    elif name == "shake":
        P["head_dx"] += 9 * math.sin(u * 17) * max(k, 0)
    elif name == "jump":
        t = clamp(u / d)
        crouch = math.sin(math.pi * clamp(t / .22)) if t < .22 else 0
        air = math.sin(math.pi * clamp((t - .22) / .58))
        land = math.sin(math.pi * clamp((t - .8) / .2))
        P["lift"] += 90 * air; P["bob"] += 20 * (crouch + land)
        to(P, air, arm_f=(152, 10), arm_b=(140, 10))
    elif name == "sit":
        to(P, ease(u / .45), leg_f=(86, 84), leg_b=(80, 82), sit=1.0, arm_f=(30, 55))
    elif name == "hit":
        k2 = envelope(u, min(d, .55), .12, .25)
        to(P, k2, lean=-20, head=-14, arm_f=(40, 30))
    elif name == "fall":
        t = clamp(u / .6)
        P["rot"] = -90 * ease(t * t) if t < 1 else -90
        to(P, ease(t), arm_f=(120, 20), arm_b=(140, 20))
    elif name == "dance":
        s = math.sin(u * 7)
        to(P, k, arm_f=(100 + 40 * s, 60), arm_b=(100 - 40 * s, 60)); P["bob"] += 9 * abs(s) * max(k, 0)
    else:
        raise ValueError("unknown action " + name)

ACTIONS = ["point", "wave", "shock", "laugh", "cry", "slump", "argue", "explain", "hold", "give", "search",
           "nod", "shake", "jump", "sit", "hit", "fall", "dance"]
MOVES = ["walk", "run", "flee"]
