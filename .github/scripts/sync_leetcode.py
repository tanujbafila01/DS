import os
import json
import re
import time
import urllib.request

SESSION = os.environ.get("LEETCODE_SESSION")
CSRF = os.environ.get("LEETCODE_CSRF_TOKEN")
TARGET_DIR = "leetcode-solutions"
STATE_FILE = ".github/scripts/.sync_state.json"

EXT_MAP = {
    "python": "py", "python3": "py", "cpp": "cpp", "java": "java",
    "c": "c", "csharp": "cs", "javascript": "js", "typescript": "ts",
    "go": "go", "rust": "rs", "kotlin": "kt", "swift": "swift", "ruby": "rb"
}

def graphql_request(query, variables):
    req = urllib.request.Request(
        "https://leetcode.com",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Cookie": f"LEETCODE_SESSION={SESSION}; csrftoken={CSRF}",
            "x-csrftoken": CSRF,
            "Referer": "https://leetcode.com",
            "User-Agent": "Mozilla/5.0"
        }
    )
    with urllib.request.urlopen(req, timeout=15) as res:
        return json.loads(res.read().decode("utf-8"))

def get_recent_submissions(offset=0, limit=20):
    query = """
    query submissionList($offset: Int!, $limit: Int!) {
      submissionList(offset: $offset, limit: $limit) {
        hasNext
        submissions { id titleSlug statusDisplay lang timestamp }
      }
    }
    """
    return graphql_request(query, {"offset": offset, "limit": limit})["data"]["submissionList"]

def get_submission_details(sub_id, slug):
    query = """
    query details($subId: Int!, $slug: String!) {
      submissionDetails(submissionId: $subId) { code }
      question(titleSlug: $slug) {
        questionFrontendId
        difficulty
        topicTags { name }
      }
    }
    """
    return graphql_request(query, {"subId": int(sub_id), "slug": slug})["data"]

def main():
    last_ts = 0
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            last_ts = json.load(f).get("last_timestamp", 0)

    newest_ts = last_ts
    offset = 0
    has_next = True

    while has_next:
        data = get_recent_submissions(offset, 20)
        has_next = data["hasNext"]
        for sub in data["submissions"]:
            ts = int(sub["timestamp"])
            if ts <= last_ts:
                has_next = False
                break
            if sub["statusDisplay"] != "Accepted":
                continue

            newest_ts = max(newest_ts, ts)
            details = get_submission_details(sub["id"], sub["titleSlug"])
            q = details["question"]
            code = details["submissionDetails"]["code"]

            difficulty = q.get("difficulty") or "Unknown"
            tags = q.get("topicTags", [])
            topic = re.sub(r'[\\/*?:"<>|]', "", tags[0]["name"]) if tags else "Uncategorized"
            num = q["questionFrontendId"].zfill(4)
            ext = EXT_MAP.get(sub["lang"], "txt")

            folder = os.path.join(TARGET_DIR, topic, difficulty)
            os.makedirs(folder, exist_ok=True)
            filepath = os.path.join(folder, f"{num}-{sub['titleSlug']}.{ext}")

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(code)
            print(f"Saved {filepath}")
            time.sleep(0.5)  # Respect rate limits

        offset += 20

    with open(STATE_FILE, "w") as f:
        json.dump({"last_timestamp": newest_ts}, f)

if __name__ == "__main__":
    main()
