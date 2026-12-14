#!/usr/bin/env python3
"""
Poll GoatCounter for new visits to yihe-csu.github.io and push Markdown
notifications via ServerChan (Server酱³ sctp* / Turbo SCT*).

Zero third-party dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

SITE = os.environ.get("GOATCOUNTER_SITE", "yihe-csu").strip()
BASE_URL = f"https://{SITE}.goatcounter.com"
SENDKEY = os.environ.get("SERVERCHAN_SENDKEY", "").strip()
API_TOKEN = os.environ.get("GOATCOUNTER_API_TOKEN", "").strip()
STATE_FILE = os.environ.get("STATE_FILE", "state.json").strip()
FORCE_TEST = os.environ.get("FORCE_TEST", "").strip().lower() in ("1", "true", "yes")
DRY_RUN = os.environ.get("DRY_RUN", "").strip().lower() in ("1", "true", "yes")

CST = timezone(timedelta(hours=8))


def http_json(url: str, headers: dict[str, str] | None = None, payload: dict | None = None, timeout: int = 15):
    req_headers = {"User-Agent": "yihe-csu-goatcounter-notifier/1.0"}
    if headers:
        req_headers.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json;charset=utf-8")
    req = urllib.request.Request(url, data=data, headers=req_headers, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        return e.code, {"error": body[:300]}
    except Exception as e:
        return 0, {"error": str(e)}


def parse_count(val) -> int:
    if isinstance(val, int):
        return val
    digits = re.sub(r"[^\d]", "", str(val or "0"))
    return int(digits) if digits else 0


def fetch_public_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    for key, path in [("total", "TOTAL"), ("en", "%2F"), ("zh", "%2Fzh.html")]:
        status, data = http_json(f"{BASE_URL}/counter/{path}.json")
        if status == 200 and isinstance(data, dict):
            counts[key] = parse_count(data.get("count"))
        else:
            counts[key] = 0
    counts["effective_total"] = max(counts["total"], counts["en"] + counts["zh"])
    return counts


def fetch_api_breakdown(endpoint: str) -> dict[str, int]:
    """Fetch a GoatCounter v0 stats breakdown (locations / toprefs / systems / browsers)."""
    if not API_TOKEN:
        return {}
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }
    url = f"{BASE_URL}/api/v0/stats/{endpoint}?limit=50"
    status, data = http_json(url, headers=headers)
    if status != 200 or not isinstance(data, dict):
        print(f"[warn] API /stats/{endpoint} returned HTTP {status}: {data}", file=sys.stderr)
        return {}
    items = data.get("stats") or []
    out: dict[str, int] = {}
    for item in items:
        name = (item.get("name") or item.get("id") or "Unknown").strip()
        cnt = parse_count(item.get("count"))
        if cnt > 0:
            out[name] = out.get(name, 0) + cnt
    return out


def diff_maps(curr: dict[str, int], prev: dict[str, int]) -> list[tuple[str, int]]:
    deltas = []
    for k, v in curr.items():
        d = v - int(prev.get(k, 0))
        if d > 0:
            deltas.append((k, d))
    deltas.sort(key=lambda x: (-x[1], x[0]))
    return deltas


def send_serverchan(title: str, desp: str, short: str = "", tags: str = "学术主页|访客"):
    if not SENDKEY:
        raise RuntimeError("SERVERCHAN_SENDKEY is not set.")
    if SENDKEY.startswith("sctp"):
        m = re.match(r"^sctp(\d+)t", SENDKEY)
        if not m:
            raise ValueError("Invalid ServerChan3 sctp SendKey format.")
        url = f"https://{m.group(1)}.push.ft07.com/send/{SENDKEY}.send"
        payload = {"title": title, "desp": desp, "tags": tags}
        if short:
            payload["short"] = short
    else:
        url = f"https://sctapi.ftqq.com/{SENDKEY}.send"
        payload = {"title": title, "desp": desp}
        if short:
            payload["short"] = short

    status, resp = http_json(url, payload=payload)
    if status != 200 or (isinstance(resp, dict) and resp.get("code") not in (0, None)):
        raise RuntimeError(f"ServerChan push failed (HTTP {status}): {resp}")
    print(f"[ok] ServerChan push succeeded: {resp}")


def load_state(path: str) -> dict | None:
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_state(path: str, state: dict):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main() -> int:
    now_cst = datetime.now(CST).strftime("%Y-%m-%d %H:%M CST")
    counts = fetch_public_counts()

    # Optional enriched stats via GoatCounter read-only API token
    locations = fetch_api_breakdown("locations")
    toprefs = fetch_api_breakdown("toprefs")
    systems = fetch_api_breakdown("systems")

    new_state = {
        "updated_at": now_cst,
        "total": counts["effective_total"],
        "en": counts["en"],
        "zh": counts["zh"],
        "locations": locations,
        "toprefs": toprefs,
        "systems": systems,
    }

    prev = load_state(STATE_FILE)
    if prev is None:
        print(f"[init] First run detected. Current total={counts['effective_total']} (en={counts['en']}, zh={counts['zh']}).")
        if not DRY_RUN:
            save_state(STATE_FILE, new_state)
        if not FORCE_TEST:
            return 0
        delta_total, delta_en, delta_zh = 0, 0, 0
        loc_delta, ref_delta, sys_delta = [], [], []
    else:
        prev_total = int(prev.get("total", 0))
        prev_en = int(prev.get("en", 0))
        prev_zh = int(prev.get("zh", 0))
        delta_total = counts["effective_total"] - prev_total
        delta_en = max(0, counts["en"] - prev_en)
        delta_zh = max(0, counts["zh"] - prev_zh)
        loc_delta = diff_maps(locations, prev.get("locations") or {})
        ref_delta = diff_maps(toprefs, prev.get("toprefs") or {})
        sys_delta = diff_maps(systems, prev.get("systems") or {})

    if delta_total <= 0 and not FORCE_TEST:
        print(f"[noop] No new visits (total={counts['effective_total']}).")
        # If API token was newly added, persist baseline breakdown without sending notification
        if API_TOKEN and not (prev or {}).get("locations") and locations and not DRY_RUN:
            save_state(STATE_FILE, new_state)
            print("[ok] Saved initial API breakdown baseline.")
        return 0

    if FORCE_TEST and delta_total <= 0:
        title = f"学术主页访客推送测试（当前累计 {counts['effective_total']}）"
        short = f"测试推送成功 · 累计 {counts['effective_total']} Visits"
    else:
        title = f"学术主页新增 +{delta_total} 位访客（累计 {counts['effective_total']}）"
        short = f"+{delta_total} 新访客 · 累计 {counts['effective_total']} Visits"

    lines = [
        f"**检测时间**：{now_cst}",
        "",
        "### 访问统计",
        f"- **全站累计**：**{counts['effective_total']}**" + (f"（新增 `+{delta_total}`）" if delta_total > 0 else ""),
        f"- **英文首页** `/`：{counts['en']}" + (f"（`+{delta_en}`）" if delta_en > 0 else ""),
        f"- **中文主页** `/zh.html`：{counts['zh']}" + (f"（`+{delta_zh}`）" if delta_zh > 0 else ""),
    ]

    if API_TOKEN:
        detail_lines = []
        if loc_delta:
            detail_lines.append("- **新增地区**：" + "、".join(f"{k} (+{v})" for k, v in loc_delta[:6]))
        elif FORCE_TEST and locations:
            top_loc = sorted(locations.items(), key=lambda x: -x[1])[:5]
            detail_lines.append("- **累计地区 Top**：" + "、".join(f"{k} ({v})" for k, v in top_loc))

        if ref_delta:
            detail_lines.append("- **新增来源**：" + "、".join(f"{k} (+{v})" for k, v in ref_delta[:6]))
        elif FORCE_TEST and toprefs:
            top_ref = sorted(toprefs.items(), key=lambda x: -x[1])[:5]
            detail_lines.append("- **累计来源 Top**：" + "、".join(f"{k} ({v})" for k, v in top_ref))

        if sys_delta:
            detail_lines.append("- **新增设备**：" + "、".join(f"{k} (+{v})" for k, v in sys_delta[:6]))
        elif FORCE_TEST and systems:
            top_sys = sorted(systems.items(), key=lambda x: -x[1])[:5]
            detail_lines.append("- **累计设备 Top**：" + "、".join(f"{k} ({v})" for k, v in top_sys))

        if detail_lines:
            lines.append("")
            lines.append("### 访客明细（GoatCounter API）")
            lines.extend(detail_lines)

    lines.extend([
        "",
        f"[查看 GoatCounter 完整后台]({BASE_URL}) · [访问学术主页](https://yihe-csu.github.io/)",
    ])
    desp = "\n".join(lines)

    if DRY_RUN:
        print("=== DRY RUN ===")
        print("TITLE:", title)
        print("SHORT:", short)
        print(desp)
        return 0

    send_serverchan(title=title, desp=desp, short=short)
    save_state(STATE_FILE, new_state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
