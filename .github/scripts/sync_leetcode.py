import os
import json
import re
import time
from curl_cffi import requests

SESSION = os.environ.get("LEETCODE_SESSION", "").strip()
CSRF = os.environ.get("LEETCODE_CSRF_TOKEN", "").strip()
TARGET_DIR = "leetcode-solutions"
STATE_FILE = ".github/scripts/.sync_state.json"
GRAPHQL_URL = "https://leetcode.com" + "/graphql"

EXT_MAP = {
    "python": "py", "python3": "py", "cpp": "cpp", "java": "java",
    "c": "c", "csharp": "cs", "javascript": "js", "typescript": "ts",
    "go": "go", "rust": "rs", "kotlin": "kt", "swift": "swift", "ruby": "rb"
}

def graphql_request(query, variables):
    headers = {
        "Content-Type": "application/json",
        "Origin": "https://leetcode.com",
        "Referer": "https://leetcode.com",
        "x-csrftoken": CSRF,
    }
    cookies = {
        "LEETCODE_SESSION": SESSION,
        "csrftoken": CSRF,
    }
    res = requests.post(
        GRAPHQL_URL,
        json={"query": query, "variables": variables},
        headers=headers,
        cookies=cookies,
        impersonate="chrome",
        timeout=15
    )
    if res.status_code != 200:
        raise RuntimeError(f"HTTP {res.status_code}: {res.text[:300]}")
    return res.json()

def get_recent_submissions(offset=0, limit=20):
    query = """
    query submissionList($offset: Int!, $limit: Int!) {
      submissionList(offset: $offset, limit: $limit) {
        hasNext
        submissions { id titleSlug statusDisplay lang timestamp }
      }
    }
    """
    data = graphql_request(query, {"offset": offset, "limit": limit})
    if "errors" in data or not data.get("data", {}).get("submissionList"):
        raise RuntimeError(f"GraphQL error (check if cookies expired): {data}")
    return data["data"]["submissionList"]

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
    if not SESSION or not CSRF:
        raise RuntimeError("Missing LEETCODE_SESSION or LEETCODE_CSRF_TOKEN environment variables.")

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
            time.sleep(0.5)

        offset += 20

    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump({"last_timestamp": newest_ts}, f)

if __name__ == "__main__":
    main()
