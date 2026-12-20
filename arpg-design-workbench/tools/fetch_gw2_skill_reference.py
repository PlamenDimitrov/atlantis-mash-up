"""Refresh the Guild Wars 2 reference snapshot from the public API and wiki infoboxes."""
import json
import re
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
SELECTION = {
    "Warrior": [
        (14388, "Ground leap; circle around landing point, enemies and self", "Leaps to the chosen spot, launching nearby foes and gaining stability."),
        (14502, "Enemy; single target", "Strikes a foe and pushes it away."),
        (14412, "Self", "Briefly reduces incoming damage and grants defensive boons."),
        (14402, "Self heal; nearby allies gain endurance", "Heals the caster, restores adrenaline and grants endurance to nearby allies."),
        (14403, "Self-centered boon area; self and allies", "Grants might and fury to the caster and nearby allies."),
        (21815, "Self", "Enters a stance that converts incoming damage into healing."),
    ],
    "Engineer": [
        (5857, "Self deployment; nearby allies", "Deploys a device that heals and regenerates health in its vicinity."),
        (5825, "Self deployment; path behind caster, enemies", "Leaves slick patches that trip approaching enemies."),
        (5968, "Self", "Refills endurance and removes immobilizing effects."),
        (6161, "Ground placement; nearby enemies", "Places a device that damages and strips boons from nearby foes."),
        (5838, "Self deployment; nearby enemies", "Deploys a device that periodically disrupts nearby foes."),
        (5868, "Ground placement; nearby allies and enemies", "Drops supplies that heal allies and disrupt nearby foes."),
    ],
    "Elementalist": [
        (5734, "Ground-centered area; enemies", "Creates a persistent storm whose effects depend on the current attunement."),
        (5569, "Self", "Heals the caster and grants a boon based on attunement."),
        (5638, "Ground-centered circle; enemies", "Blasts the chosen area with an energy burst."),
        (5507, "Self", "Channels healing over time and removes conditions."),
        (5639, "Self", "Grants protection and stability, then barrier based on unique boons."),
        (5641, "Self shield; nearby enemies on burst", "Blocks attacks and bursts for damage after three blocks."),
    ],
    "Guardian": [
        (9128, "Ground-centered circle; allies and enemies", "Creates a shelter that heals allies and obstructs foes and projectiles."),
        (9187, "Ground-centered circle; allies and enemies", "Leaves a field that burns foes and cleanses allied conditions."),
        (9083, "Directional area; self and allies", "Channels healing to the caster and allies in front."),
        (9246, "Ground placement; ally in area, then nearby allies", "Moves to an ally in the selected area and heals around that ally."),
        (9154, "Self", "Becomes invulnerable while refreshing other virtues."),
        (9245, "Self", "Removes a condition and damages nearby enemies."),
    ],
}

def main():
    ids = [str(i) for group in SELECTION.values() for i, _, _ in group]
    response = requests.get("https://api.guildwars2.com/v2/skills", params={"ids": ",".join(ids)}, timeout=60)
    response.raise_for_status()
    skills = {s["id"]: s for s in response.json()}
    output = []
    for cls, group in SELECTION.items():
        for ident, target, summary in group:
            skill = skills[ident]
            assert cls in skill.get("professions", []), (cls, ident)
            wiki = requests.get("https://wiki.guildwars2.com/api.php", params={
                "action": "parse", "page": skill["name"], "prop": "wikitext", "format": "json"
            }, timeout=40)
            wiki.raise_for_status()
            raw = wiki.json().get("parse", {}).get("wikitext", {}).get("*", "")
            infobox = raw.split("}}", 1)[0]
            wiki_id = re.search(r"\|\s*id\s*=\s*(\d+)", raw.split("==", 1)[0])
            # Homonymous pages can describe a different skill.
            activation = re.search(r"^\|\s*activation\s*=\s*([^\n|]+)", raw.split("==", 1)[0], re.M) if wiki_id and int(wiki_id[1]) == ident else None
            facts = []
            for f in skill.get("facts", []):
                facts.append({k: v for k, v in f.items() if k not in ("icon", "description")})
            traits = [{k: v for k, v in f.items() if k not in ("icon", "description")} for f in skill.get("traited_facts", [])]
            output.append({
                "name": skill["name"], "cls": cls, "id": ident, "summary": summary,
                "target": target, "activation": activation[1].strip() if activation else "",
                "facts": facts, "traitedFacts": traits, "icon": skill.get("icon", ""),
                "source": "https://api.guildwars2.com/v2/skills?ids=" + str(ident),
                "wiki": "https://wiki.guildwars2.com/wiki/" + quote(skill["name"].replace(" ", "_"))
            })
    dest = ROOT / "server/import/gw2-skill-reference.json"
    dest.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {len(output)} skills to {dest}")

if __name__ == "__main__":
    main()
