#!/usr/bin/env python3
"""Screenplay for 'The Brown Envelope'; writes film.json next to this file."""
import json, os

def S(who, text, on=None, z=1.6, expr=None, do=(), sfx=(), **kw):
    """A spoken beat. expr is the speaker's face, or a dict for several faces."""
    e = expr if isinstance(expr, dict) else ({who: expr or "neutral"} if who != "narrator" else {})
    shot = {"on": on if on is not None else (who if who != "narrator" else 960), "zoom": z}
    for k in ("move", "to", "shake", "follow"):
        if k in kw:
            shot[k] = kw.pop(k)
    b = {"say": [who, text], "expr": e, "shot": shot, "do": [dict(zip(("who", "action", "at"), d[:3]), **(d[3] if len(d) > 3 else {})) for d in do], "sfx": [list(s) for s in sfx]}
    b.update(kw)
    return b

def A(i, x, face=1, **kw):
    return dict(id=i, x=x, face=face, **kw)

SCENES = [
 {"location": "living_room", "tod": "night", "music": "tense", "purpose": "hook: the school fees have vanished",
  "actors": [A("mama", 1000), A("adaeze", 1380, -1)], "beats": [
   S("mama", "It's gone! Forty thousand naira. Gone!", z=2.0, expr="panic", do=[("mama", "search", 0, {"dur": 2.6})], sfx=[("sting", 0)], shake=True, lead=.1),
   S("adaeze", "Mummy, what is gone?", on=1190, z=1.5, expr={"adaeze": "shock", "mama": "panic"}, turn={"mama": 1}, do=[("adaeze", "shock", 0, {"dur": 1.2})]),
   S("mama", "Your school fees. The brown envelope. It was inside my bag.", z=1.75, expr="sad", move="push"),
   S("adaeze", "But the school said tomorrow is the last day.", expr="sad", z=1.9),
   S("narrator", "If that envelope stayed lost, Adaeze would not write her final exam.", on=1190, z=1.3, move="pull", do=[("mama", "slump", .2, {"dur": 4})]),
   S("narrator", "So where did it go? To answer that, we must go back to the morning.", on=1190, z=1.2, move="push"),
 ]},
 {"location": "market", "tod": "morning", "music": "warm", "purpose": "setup: the money, the trader, the keke rider",
  "actors": [A("mama", 800), A("bisi", 1330, -1), A("tunde", 1900, -1, hidden=True)], "beats": [
   S("narrator", "Mama Ngozi sold pepper and tomatoes. For five months she saved, one note at a time.", on=960, z=1.15, move="pan", to="mama", sfx=[("crowd", 0), ("crowd", 3)], do=[("mama", "explain", 1, {"dur": 3})]),
   S("mama", "Thirty eight, thirty nine, forty. My daughter will write that exam.", z=2.0, expr="smile", do=[("mama", "hold", 0)]),
   S("bisi", "Ah, Mama Ngozi! That's a very fat envelope.", on=1060, z=1.4, expr="smile", do=[("bisi", "point", .3, {"dur": 2})]),
   S("mama", "Lower your voice, Bisi. It is school fees.", expr="neutral", on=1060, z=1.55, do=[("mama", "drop", .4), ("mama", "shake", .2, {"dur": 1.2})], sfx=[("paper", .4)]),
   S("narrator", "By evening, the rain was coming. She waved down a keke.", on="mama", z=1.25, do=[("mama", "wave", 1.6, {"dur": 1.6}), ("tunde", "walk", .3, {"to": 1100}), ("bisi", "walk", .2, {"to": 1900})]),
   S("tunde", "Enter, Mama. I will reach your street before the rain.", on=960, z=1.55, expr="smile", turn={"mama": 1, "tunde": -1}, do=[("tunde", "explain", 0, {"dur": 3})], sfx=[("horn", 0)]),
 ]},
 {"location": "compound", "tod": "dusk", "music": "tense", "weather": "rain", "purpose": "the villain offers a trap",
  "actors": [A("mama", 820), A("kola", 2050, -1, hidden=True), A("adaeze", 560)], "beats": [
   S("narrator", "Then the one man nobody wants to see at night came to the gate.", on=1100, z=1.2, sfx=[("knock", .1)], do=[("kola", "walk", .6, {"to": 1220})], move="push"),
   S("kola", "Good evening. I hear somebody has lost something.", z=1.9, expr="smile", sfx=[("sting", 0)], do=[("kola", "explain", 0, {"dur": 3})]),
   S("mama", "Who told you that, Chief Kola?", z=1.8, expr="mad", turn={"mama": 1}),
   S("kola", "In this street, walls have ears. I can lend you forty thousand tonight.", on=1020, z=1.35, expr="smile", do=[("kola", "give", 1.6, {"dur": 2.4})], sfx=[("paper", 2.4)]),
   S("kola", "You will only pay me back eighty. Or I take your stall.", z=2.1, expr="mad", move="push", do=[("kola", "point", .5, {"dur": 2.5})]),
   S("adaeze", "Mummy, please don't. The stall is all we have.", z=1.9, expr="sad", turn={"adaeze": 1}),
   S("mama", "Give me till morning.", z=2.0, expr="sad", do=[("mama", "slump", 0, {"dur": 2})], hold=.8),
   S("kola", "Morning. Not one minute after.", on=1020, z=1.3, expr="neutral", turn={"kola": 1}, do=[("kola", "walk", 1.4, {"to": 2000})], hold=1.6),
 ]},
 {"location": "street", "tod": "dusk", "music": "tense", "purpose": "gossip turns suspicion on Tunde",
  "actors": [A("mama", 780), A("bisi", 1120, -1), A("tunde", 2000, -1, hidden=True), A("emeka", 500)], "beats": [
   S("bisi", "Think well. Who was the last person close to your bag?", on=950, z=1.5, expr="neutral", do=[("bisi", "explain", 0, {"dur": 3})], sfx=[("car", 0)]),
   S("mama", "The keke boy. Tunde.", z=2.0, expr="shock", sfx=[("sting", .2)], move="push"),
   S("bisi", "Those boys! Today they carry you, tomorrow they carry your money.", z=1.8, expr="mad", do=[("bisi", "argue", 0, {"dur": 3.5})]),
   S("narrator", "Nobody had seen anything. But by nightfall, the whole street had decided.", on=900, z=1.15, move="pan", to="emeka", do=[("emeka", "nod", 2, {"dur": 1.4})]),
   S("tunde", "Mama, you sent for me?", on=1180, z=1.4, expr="smile", do=[("tunde", "walk", 0, {"to": 1420}), ("bisi", "walk", 0, {"to": 1700, "then": -1})], lead=1.6),
   S("mama", "Where is my money? You thief!", z=1.95, expr="mad", turn={"mama": 1}, shake=True, sfx=[("sting", 0)], do=[("mama", "point", 0, {"dur": 2.6})]),
   S("tunde", "Me? I swear on my mother, I did not take anything.", z=1.9, expr="shock", do=[("tunde", "shock", 0, {"dur": 1.4})]),
   S("mama", "Then bring it back before morning, or I call the whole junction.", on=1100, z=1.3, expr="mad", do=[("mama", "argue", 0, {"dur": 3.8})]),
   S("tunde", "I understand.", z=2.1, expr="sad", do=[("tunde", "slump", 0, {"dur": 2})], hold=1.4),
 ]},
 {"location": "bus_stop", "tod": "night", "music": "sad", "weather": "rain", "purpose": "the turn: Tunde finds it and is tempted",
  "actors": [A("tunde", 700, -1)], "beats": [
   S("narrator", "Tunde did not go home. His own mother was sick, and her medicine was finished.", on="tunde", z=1.2, move="push", do=[("tunde", "slump", 0, {"dur": 5})]),
   S("tunde", "They call me thief. For what?", z=1.9, expr="sad"),
   S("narrator", "He bent to wipe the back seat. And something was stuck underneath.", on=400, z=1.5, do=[("tunde", "walk", 0, {"to": 260, "then": -1}), ("tunde", "search", 1.8, {"dur": 2.2})], follow=False),
   S("tunde", "No way. The brown envelope.", z=2.1, expr="shock", sfx=[("paper", 0), ("sting", .3)], do=[("tunde", "take", 0), ("tunde", "shock", .1, {"dur": 1.3})]),
   S("tunde", "Forty thousand. This can buy Mama's medicine for three months.", z=1.8, expr="neutral", move="push"),
   S("narrator", "Nobody saw him find it. Nobody would ever know.", on="tunde", z=1.4, move="drift", hold=1.2),
   S("tunde", "But I will know.", z=2.2, expr="neutral", move="push", do=[("tunde", "nod", .2, {"dur": .9})], hold=1.6),
 ]},
 {"location": "compound", "tod": "morning", "music": "hope", "purpose": "payoff: the truth arrives in front of everyone",
  "actors": [A("mama", 800), A("kola", 1230, -1), A("baba", 1480, -1), A("bisi", 440), A("tunde", 2100, -1, hidden=True, hold="envelope")], "beats": [
   S("kola", "It is morning. Sign here, Mama.", on=1010, z=1.45, expr="smile", do=[("kola", "give", .3, {"dur": 2.5, "item": "phone"})], sfx=[("paper", .3)]),
   S("narrator", "Her hand was already on the paper, when a horn sounded at the gate.", on="mama", z=1.8, sfx=[("horn", 2.6), ("horn", 3.1)]),
   S("tunde", "Mama, wait! Don't sign anything!", on=1500, z=1.2, expr="panic", do=[("tunde", "run", 0, {"to": 1000}), ("kola", "walk", 0, {"to": 1350, "then": -1}), ("mama", "walk", .2, {"to": 720, "then": 1})], shake=True),
   S("tunde", "It fell under my seat. Count it. Every note is there.", on=860, z=1.6, expr="neutral", turn={"tunde": -1}, do=[("tunde", "give", .2, {"dur": 2.6}), ("mama", "take", 1.8)], sfx=[("paper", 1.8)]),
   S("mama", "Thirty nine. Forty. It's complete.", z=2.0, expr="shock", sfx=[("chime", 1.6)], move="push"),
   S("baba", "I have lived seventy years. A poor boy who returns money in the dark is rich.", z=1.7, expr="smile", do=[("baba", "explain", 0, {"dur": 4})]),
   S("kola", "This is nonsense. I am going.", on=1300, z=1.4, expr="mad", turn={"kola": 1}, do=[("kola", "walk", 1.2, {"to": 2200})], sfx=[("thud", .1)]),
   S("mama", "Tunde, I called you a thief in front of everybody. Forgive me.", on=860, z=1.55, expr={"mama": "sad", "bisi": "sad", "tunde": "neutral"}, do=[("mama", "slump", 0, {"dur": 3})]),
   S("tunde", "Just tell them in front of everybody too.", z=2.0, expr="smile", hold=1.2),
 ]},
 {"location": "school", "tod": "noon", "music": "hope", "purpose": "resolution and last image",
  "actors": [A("adaeze", 760), A("mama", 1020, -1), A("tunde", 1330, -1), A("emeka", 500)], "beats": [
   S("narrator", "And she did. At the market, at the junction, even at church.", on=900, z=1.2, move="pull", do=[("mama", "explain", 0, {"dur": 3.5})], expr=None),
   S("adaeze", "Uncle Tunde, I will not fail this exam. I promise.", on=900, z=1.7, expr="smile", turn={"adaeze": 1}, do=[("adaeze", "jump", 2.2, {"dur": 1.1})]),
   S("narrator", "Mama Ngozi never looked for another keke again. And Tunde's mother got her medicine, because the whole street put money together.", on=960, z=1.15, move="push", do=[("tunde", "wave", 3, {"dur": 2}), ("emeka", "dance", 4, {"dur": 3})], expr=None),
   S("narrator", "The truth may come late. But it knows the road home.", on="adaeze", z=1.5, move="pull", do=[("adaeze", "wave", 1, {"dur": 2})], hold=2.5, title="THE BROWN ENVELOPE"),
 ]},
]
FILM = {"title": "The Brown Envelope", "fps": 30, "voices": {
   "narrator": {"voice": "en-NG-AbeoNeural", "rate": "-4%", "pitch": "-4Hz"},
   "mama": {"voice": "en-NG-EzinneNeural", "pitch": "-6Hz"},
   "adaeze": {"voice": "en-NG-EzinneNeural", "pitch": "+28Hz", "rate": "+4%"},
   "bisi": {"voice": "en-KE-AsiliaNeural", "pitch": "+6Hz", "rate": "+6%"},
   "tunde": {"voice": "en-NG-AbeoNeural", "pitch": "+14Hz", "rate": "+3%"},
   "kola": {"voice": "en-KE-ChilembaNeural", "pitch": "-14Hz", "rate": "-8%"},
   "baba": {"voice": "en-TZ-ElimuNeural", "pitch": "-10Hz", "rate": "-12%"}},
 "scenes": SCENES}
if __name__ == "__main__":
    json.dump(FILM, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film.json"), "w"), indent=1)
