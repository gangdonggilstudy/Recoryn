"""Download the log of one failed CI job (read-only GitHub API; token from git credential)."""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

run_id, job_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
result = subprocess.run(
    ["git", "credential", "fill"],
    input="protocol=https\nhost=github.com\nusername=gangdonggilstudy\n\n",
    text=True, capture_output=True, check=True, timeout=20,
    env={**os.environ, "GCM_INTERACTIVE": "never"},
)
token = dict(l.split("=", 1) for l in result.stdout.splitlines() if "=" in l)["password"]
headers = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "Recoryn-unit-verification",
    "X-GitHub-Api-Version": "2022-11-28",
    "Authorization": "Bearer " + token,
}
base = "https://api.github.com/repos/gangdonggilstudy/Recoryn/actions"
with urllib.request.urlopen(urllib.request.Request(f"{base}/runs/{run_id}/jobs", headers=headers), timeout=20) as r:
    jobs = json.loads(r.read())["jobs"]
job = next(j for j in jobs if j["name"] == job_name)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


opener = urllib.request.build_opener(NoRedirect)
try:
    opener.open(urllib.request.Request(f"{base}/jobs/{job['id']}/logs", headers=headers), timeout=60)
    raise SystemExit("expected a redirect")
except urllib.error.HTTPError as error:
    location = error.headers["Location"]
# The signed storage URL carries its own authorization; send no GitHub token there.
with urllib.request.urlopen(urllib.request.Request(location, headers={"User-Agent": "Recoryn"}), timeout=60) as r:
    data = r.read(50 * 1024 * 1024)
open(out, "wb").write(data)
print("saved", len(data), "bytes from job", job["id"])
