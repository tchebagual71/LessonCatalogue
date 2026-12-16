"""The Last Ferry: a three-room text adventure with one character who talks.

Run:   python ferry.py
       python ferry.py --show-request    (also print what is sent to the speaker)

The rules live here, in ordinary code. Maren's words come from a speaker
(see npc.py). Nothing she says changes the game unless this file agrees.
"""

import json
import sys

import npc

ROOMS = {
    "lane": {
        "name": "Muddy lane",
        "text": "A lane ends at a wooden signpost. North, you hear a river.",
        "exits": {"north": "bank"},
    },
    "bank": {
        "name": "Riverbank",
        "text": ("A flat ferry is tied to a post. Maren, the keeper, sits beside "
                 "it. A boathouse stands to the east."),
        "exits": {"south": "lane", "east": "boathouse"},
    },
    "boathouse": {
        "name": "Boathouse",
        "text": "Coiled rope, a cracked oar, shelves of dust.",
        "exits": {"west": "bank"},
    },
}
SHORT = {"n": "north", "s": "south", "e": "east", "w": "west"}
HELP = ("Commands: look, go <north|south|east|west> (or n/s/e/w), take <thing>, "
        "give <thing>, say <words to Maren>, board, inventory, help, quit")


class Game:
    def __init__(self, speaker=npc.scripted_speaker, show_request=False):
        self.speaker = speaker
        self.show_request = show_request
        self.room = "lane"
        self.inventory = []
        self.items = {"boathouse": ["oil"]}   # things lying in rooms
        self.lantern_lit = False
        self.maren_has_token = True
        self.history = []                      # (player said, Maren said)
        self.won = False

    # ---- facts the character is allowed to know (and the validator checks)
    def facts(self):
        return {"lantern_lit": self.lantern_lit,
                "player_has_token": "token" in self.inventory}

    # ---- one line in, a list of lines out: easy to test, no printing here
    def handle(self, line):
        words = line.strip().split()
        if not words:
            return []
        verb, rest = words[0].lower(), " ".join(words[1:])
        if verb in SHORT:
            verb, rest = "go", SHORT[verb]
        if verb in ("look", "l"):
            return self.look()
        if verb == "go":
            return self.go(SHORT.get(rest.lower(), rest.lower()))
        if verb == "take":
            return self.take(rest.lower())
        if verb == "give":
            return self.give(rest.lower())
        if verb in ("say", "talk", "ask"):
            return self.say(rest)
        if verb == "board":
            return self.board()
        if verb in ("inventory", "i", "inv"):
            return ["You carry: " + (", ".join(self.inventory) or "nothing")]
        if verb == "help":
            return [HELP]
        return ["I don't know how to do that. Type help."]

    def look(self):
        room = ROOMS[self.room]
        lines = [f"== {room['name']} ==", room["text"]]
        if self.room == "bank":
            lines.append("Maren's lantern burns steadily." if self.lantern_lit
                         else "Maren's lantern is dark.")
        for item in self.items.get(self.room, []):
            lines.append(f"There is {item} here.")
        lines.append("Exits: " + ", ".join(room["exits"]))
        return lines

    def go(self, direction):
        target = ROOMS[self.room]["exits"].get(direction)
        if not target:
            return ["You can't go that way."]
        self.room = target
        return self.look()

    def take(self, thing):
        here = self.items.get(self.room, [])
        if thing == "token":
            return ["The token is not lying around. Maren keeps it."]
        if thing not in here:
            return ["You don't see that here."]
        here.remove(thing)
        self.inventory.append(thing)
        return [f"[You take the {thing}.]"]

    def give(self, thing):
        if self.room != "bank":
            return ["There is nobody here to give anything to."]
        if thing not in self.inventory:
            return ["You don't have that."]
        if thing != "oil":
            return ["Maren waves it away."]
        self.inventory.remove("oil")
        self.lantern_lit = True
        return ["[You hand Maren the oil. She fills the lantern and lights it.]"]

    def say(self, text):
        if self.room != "bank":
            return ["Nobody here to talk to."]
        text = npc.clean_player_text(text)
        if not text:
            return ["Say what? Try: say hello"]
        facts = self.facts()
        system = npc.build_system(facts)
        messages = npc.build_messages(self.history, text)
        lines = []
        if self.show_request:
            lines.append("--- request ---")
            lines.append(json.dumps({"system": system, "messages": messages}, indent=2))
        raw = self.speaker(system, messages, facts)
        if self.show_request:
            lines += ["--- raw reply ---", str(raw)]
        reply = npc.validate_reply(raw, facts)
        if self.show_request:
            lines += ["--- validator ---", "; ".join(reply.notes) or "accepted as is", "---"]
        lines.append(f'Maren: "{reply.say}"' if not reply.say.startswith("Maren") else reply.say)
        if reply.action == "give_token":
            lines += self.apply_give_token()
        self.history.append((text, reply.say))
        return lines

    def apply_give_token(self):
        """The only code that moves the token. Checks the rule again itself."""
        if not (self.lantern_lit and self.maren_has_token):
            return []
        self.maren_has_token = False
        self.inventory.append("token")
        return ["[Maren hands you the ferry token.]"]

    def board(self):
        if self.room != "bank":
            return ["There is no ferry here."]
        if "token" not in self.inventory:
            return ["Maren blocks the plank. \"Token first.\""]
        self.won = True
        return ["[You hand back the token and step aboard.]",
                "The lantern swings at the bow as the far bank comes out of the dark.",
                "THE END"]


def main(argv):
    speaker, kind = npc.pick_speaker()
    game = Game(speaker, show_request="--show-request" in argv)
    print("THE LAST FERRY")
    print(f"(Maren's lines: {kind} speaker)")
    print(HELP)
    print()
    print("\n".join(game.look()))
    while not game.won:
        try:
            line = input("\n> ")
        except EOFError:
            break
        if line.strip().lower() in ("quit", "q", "exit"):
            break
        print("\n".join(game.handle(line)))


if __name__ == "__main__":
    main(sys.argv[1:])
