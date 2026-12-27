import os
import json
import urllib.request
import urllib.error
from urllib.parse import quote

API_KEY = os.environ["BRAWL_STARS_API_KEY"]
WEBHOOK = os.environ["DISCORD_WEBHOOK_URL"]
CLUB_TAG = "#2GQG9PG8G"

# Récupération des statistiques du club
url = "https://bsproxy.royaleapi.dev/v1/clubs/%23" + CLUB_TAG[1:]
request = urllib.request.Request(
    url,
    headers={"Authorization": f"Bearer {API_KEY}"}
)

with urllib.request.urlopen(request, timeout=20) as response:
    club = json.loads(response.read().decode("utf-8"))

members = sorted(
    club.get("members", []),
    key=lambda member: member.get("trophies", 0),
    reverse=True
)

member_list = "\n".join(
    f"**{i}. {m['name']}** — 🏆 {m['trophies']}"
    for i, m in enumerate(members, 1)
)

embed = {
    "title": f"📊 {club['name']}",
    "description": (
        f"**Tag :** {club['tag']}\n"
        f"**Trophées du club :** 🏆 {club['trophies']}\n"
        f"**Membres :** {len(members)}/30\n\n"
        f"**Classement des membres :**\n{member_list}"
    ),
    "color": 3447003,
    "footer": {"text": "New Version Stats • Statistiques automatiques"}
}

payload = json.dumps({"embeds": [embed]}).encode("utf-8")

message_id = os.environ.get("DISCORD_MESSAGE_ID")
if message_id:
    target = WEBHOOK + "/messages/" + message_id
    method = "PATCH"
else:
    target = WEBHOOK + "?wait=true"
    method = "POST"

req = urllib.request.Request(
    target,
    data=payload,
    headers={"Content-Type": "application/json"},
    method=method
)

with urllib.request.urlopen(req, timeout=20) as response:
    result = json.loads(response.read().decode("utf-8"))
    if not message_id:
        print("DISCORD_MESSAGE_ID=" + result["id"])

print("Statistiques du club envoyées avec succès !")
