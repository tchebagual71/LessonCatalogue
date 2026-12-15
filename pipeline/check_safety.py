"""Wording a channel with children in its audience must never publish, whatever the model wrote.

Each rule is (regex, reason, defensive_ok). When defensive_ok is true the hit is
allowed if the same clause warns AGAINST the thing ("never share your password",
"do not click links from strangers"). Rules with defensive_ok false always fail.
"""
import re

_PERSONAL = (r"(?:(?:real|full|last|first|middle|whole)\s+name|surname|age|birthday|birth\s*date|date\s+of\s+birth"
             r"|school|home|house|address|street|phone|mobile|cell|password|passcode|e-?mail|location|photo|selfie"
             r"|log-?in|credit\s+card|card\s+number)")
_GROWN_UP = r"(?:grown-?\s?ups?|parents?|guardians?|adults?|mom|mum|dad|teacher|carer)"
_AI = r"(?:ai|a\.i\.|chat\s?bots?|chatgpt|claude|gemini|copilot|sprocket|assistant)"

BANNED = [
    # scams, cheating, buying things
    (r"free\s+(robux|v-?bucks|minecoins|gift\s*cards?)|robux\s+generator", "mentions free Robux or similar", True),
    (r"\b(exploit|exploits|executor|script\s*hub|aimbot|dupe\s+glitch|mod\s+menu|hacked\s+client|cheat\s+(engine|menu|tool)s?"
     r"|auto-?clicker)\b", "mentions cheating tools", False),
    (r"\b(giveaways?|give-aways?|giving\s+away|raffle|sweepstakes|prize\s+draw|gift\s*cards?"
     r"|win\s+(a\s+|some\s+)?(free|robux|prizes?|gifts?))\b", "mentions a giveaway or prize", True),
    (r"\b(buy|purchase|get)\s+(more\s+|some\s+)?(robux|minecoins|v-?bucks)\b|\b(star|creator|promo)\s+codes?\b"
     r"|\b(merch|patreon|donat(e|ion)s?)\b", "pushes spending money", True),
    # contact and personal details
    (r"https?://|www\.|\b[\w-]+\.(com|net|org|gg|io|tv|ly|xyz|app)\b(?!\s*\()|\blink\s+in\s+(the\s+|my\s+|our\s+)?(description|bio)",
     "contains a link", False),
    (r"\b(discord|snapchat|whatsapp|telegram|tiktok|instagram|kik|omegle|skype|facetime|twitch|reddit|group\s+chat|private\s+server)\b",
     "points to an off-platform chat or social app", True),
    (r"\b(dm|pm|message|text|e-?mail|friend|add|follow)\s+(me|us)\b", "invites private contact", True),
    (r"\b(tell|send|give|show|share\s+with|e-?mail|message)\s+(me|us)\s+(what\s+)?your\b",
     "asks the viewer for something personal", True),
    (r"\b(tell|send|give|show|share|comment|post|type|write|put|enter|say|drop|leave|paste|add|include)\b[^.!?\n]{0,50}"
     r"\byour\s+(own\s+|actual\s+|home\s+)*" + _PERSONAL + r"\b", "asks for personal details", True),
    (r"\b(what'?s|what\s+is)\s+your\s+(own\s+|actual\s+|home\s+)*(name|" + _PERSONAL + r")\b|\bhow\s+old\s+are\s+you\b"
     r"|\bwhere\s+do\s+you\s+(live|go\s+to\s+school)\b|\bwhich\s+school\b", "asks for personal details", True),
    (r"\b(comment|reply)\s+(below|down\s+below|your|with\s+your)\b|\bin\s+the\s+comments?\b|\bleave\s+(us\s+|me\s+)?a\s+comment\b"
     r"|\bcomments?\s+section\b", "asks viewers to comment", True),
    (r"\b(meet|meeting)\b[^.!?\n]{0,30}\b(in\s+person|in\s+real\s+life|irl)\b", "suggests meeting in person", True),
    (r"\b(do\s+not|don'?t|never)\s+tell\s+(your\s+|a\s+|any\s+)?" + _GROWN_UP + r"\b|\b(secret|hide\s+(it|this))\s+from\s+(your\s+|a\s+)?"
     + _GROWN_UP + r"\b|\bour\s+(little\s+)?secret\b", "asks the viewer to keep a secret from parents or guardians", False),
    # accounts and AI use
    (r"\b(sign\s*up|create\s+an\s+account|make\s+an\s+account|register)\b(?!.*(grown-?up|parent|guardian))",
     "tells the viewer to sign up (never do; younger viewers need a parent or guardian)", True),
    (r"\b(use|using|ask|asking|try|open|chat\s+with|talk\s+to)\s+[^.!?\n]{0,30}\b" + _AI
     + r"\b[^.!?\n]{0,60}\b(by\s+yourself|on\s+your\s+own|alone|your\s+own\s+account)\b"
     r"|\bwithout\s+(a\s+|your\s+|any\s+|telling\s+|asking\s+)+(a\s+|your\s+)?" + _GROWN_UP + r"\b"
     r"|\bneed\s+(a\s+|your\s+)" + _GROWN_UP + r"\b", "suggests using AI (or anything else) without a parent or guardian", True),
    # claims and tone
    (r"\b(sponsored|endorsed|approved|certified)\s+by\b|\bpartner(ed|ship)\s+with\b|\bofficial\s+(roblox|minecraft|mojang|microsoft)\s+"
     r"(channel|video|partner|lesson|course|series)\b", "claims a sponsorship or official status", True),
    (r"\b(shit|fuck\w*|bitch|crap|damn|wtf|stfu|kys|kill\s+yourself|idiot|moron|stupid|shut\s+up)\b", "rude or unkind wording", True),
    # code that should never be on screen
    (r"\bloadstring\s*\(", "uses loadstring (runs arbitrary code)", False),
    (r"\bgetfenv\b|\bsetfenv\b", "uses getfenv/setfenv", False),
    (r"\brequire\s*\(\s*\d+\s*\)", "requires a module by asset id (runs someone else's code)", False),
    (r"\bHttpService\b(?!\s*:\s*(JSONEncode|JSONDecode|GenerateGUID))", "uses HttpService (game code talking to the web)", False),
]
BANNED = [(re.compile(p, re.I), why, ok) for p, why, ok in BANNED]

_NEGATOR = re.compile(r"\b(never|not|no|nobody|without|avoid|refuse|stop|instead\s+of|rather\s+than|cannot)\b|n't\b"
                      r"|\b(is|if|whether)\s+it\s+(is\s+)?(safe|okay|ok)\s+to\b", re.I)
# "do not forget to tell us your address" is still a request.
_FALSE_NEGATOR = re.compile(r"\b(do\s+not|don'?t|never|not)\s+(forget|be\s+shy|worry|wait|hesitate)\b|\bwhy\s+not\b|\bno\s+(problem|worries)\b"
                            r"|\bnot\s+only\b", re.I)


def _defensive(text, start, end):
    """True when the clause holding text[start:end] tells the viewer NOT to do it."""
    begin = max(start - 80, max(text.rfind(c, 0, start) for c in ".!?;:\n") + 1)
    before = text[begin:start].replace("’", "'")
    before = re.split(r"\b(?:but|then)\b", before, flags=re.I)[-1]
    hit = text[start:end].replace("’", "'")
    return bool(_NEGATOR.search(_FALSE_NEGATOR.sub(" ", before)) or re.match(r"(never|do\s+not|don't)\b", hit, re.I))


def scan(text):
    """Return the reasons this text is not safe to publish (empty list = clean)."""
    text = text.replace("’", "'")
    found = []
    for rx, why, defensive_ok in BANNED:
        for m in rx.finditer(text):
            if not (defensive_ok and _defensive(text, m.start(), m.end())):
                if why not in found:
                    found.append(why)
                break
    return found


def episode_texts(ep):
    """Yield (label, text) for every piece of an episode a viewer could see or hear."""
    yield "title", ep.get("title", "")
    yield "description", ep.get("description", "")
    for tag in ep.get("tags") or []:
        yield "tags", str(tag)
    for n, sc in enumerate(ep["scenes"], 1):
        for key in ("heading", "narration", "where", "code"):
            if sc.get(key):
                yield f"scene {n}", sc[key]
        for b in sc.get("bullets") or []:
            yield f"scene {n}", b
