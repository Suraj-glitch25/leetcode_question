import json
import os
import urllib.request

USERNAME = os.environ["LEETCODE_USERNAME"]
QUERY = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
  }
  allQuestionsCount {
    difficulty
    count
  }
  matchedUser(username: $username) {
    submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
        submissions
      }
    }
  }
}
"""

request = urllib.request.Request(
    "https://leetcode.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"username": USERNAME}}).encode(),
    headers={"Content-Type": "application/json", "User-Agent": "GitHub-Profile-Sync"},
)
with urllib.request.urlopen(request, timeout=30) as response:
    payload = json.loads(response.read().decode())

if "errors" in payload:
    raise RuntimeError(payload["errors"])

user = payload["data"]["matchedUser"]
if not user:
    raise RuntimeError(f"LeetCode user not found: {USERNAME}")

solved = {item["difficulty"]: item["count"] for item in payload["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]}
total = {item["difficulty"]: item["count"] for item in payload["data"]["allQuestionsCount"]}
stats = {
    "username": user["username"],
    "solved": solved,
    "total": total,
}

with open("leetcode-stats.json", "w", encoding="utf-8") as file:
    json.dump(stats, file, indent=2)

start = "<!-- LEETCODE-STATS:START -->"
end = "<!-- LEETCODE-STATS:END -->"
block = "\n".join([
    start,
    "## LeetCode Stats",
    "",
    f"[LeetCode profile](https://leetcode.com/u/{USERNAME}/)",
    "",
    "| Difficulty | Solved | Total |",
    "|---|---:|---:|",
    "| Easy | %d | %d |" % (solved.get("Easy", 0), total.get("Easy", 0)),
    "| Medium | %d | %d |" % (solved.get("Medium", 0), total.get("Medium", 0)),
    "| Hard | %d | %d |" % (solved.get("Hard", 0), total.get("Hard", 0)),
    "| **All** | **%d** | **%d** |" % (solved.get("All", 0), total.get("All", 0)),
    end,
])

try:
    with open("README.md", "r", encoding="utf-8") as file:
        readme = file.read()
except FileNotFoundError:
    readme = "# leetcode_question\n"

if start in readme:
    before = readme.split(start, 1)[0]
    after = readme.split(end, 1)[1]
    readme = before + block + after
else:
    readme = readme.rstrip() + "\n\n" + block + "\n"

with open("README.md", "w", encoding="utf-8") as file:
    file.write(readme)
