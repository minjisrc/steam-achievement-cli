#!/usr/bin/env python3
"""Read-only Steam achievement tracker sorted by global unlock percentage."""

import argparse
import json
import os
import shutil
import sys
import textwrap
import urllib.error
import urllib.parse
import urllib.request


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url, headers={"User-Agent": "steam-ach-cli/1.1"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit(
            f"HTTP Error {e.code} for {url}\n"
            "Check your API key, SteamID, and public profile settings."
        )
    except urllib.error.URLError as e:
        sys.exit(f"Network error: {e.reason}")


def get_current_game(steamid: str, api_key: str) -> str | None:
    params = urllib.parse.urlencode({"key": api_key, "steamids": steamid})
    url = (
        "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v0002/"
        f"?{params}"
    )
    data = fetch_json(url)
    players = data.get("response", {}).get("players", [])
    if not players:
        return None
    return players[0].get("gameid")


def get_global_percentages(appid: str) -> dict[str, float]:
    url = (
        "https://api.steampowered.com/ISteamUserStats/"
        "GetGlobalAchievementPercentagesForApp/v0002/"
        f"?gameid={urllib.parse.quote(appid)}"
    )
    data = fetch_json(url)
    items = data.get("achievementpercentages", {}).get("achievements", [])
    return {item["name"]: float(item["percent"]) for item in items}


def get_player_achievements(
    appid: str, steamid: str, api_key: str, lang: str
) -> tuple[str, list[dict]]:
    params = urllib.parse.urlencode({
        "appid": appid,
        "steamid": steamid,
        "key": api_key,
        "l": lang,
    })
    url = (
        "https://api.steampowered.com/ISteamUserStats/"
        f"GetPlayerAchievements/v0001/?{params}"
    )
    data = fetch_json(url)
    stats = data.get("playerstats", {})
    if not stats.get("success", False):
        err = stats.get("error", "Unknown error")
        sys.exit(
            f"Steam API error: {err} "
            "(is your profile & Game Details set to Public?)"
        )
    return stats.get("gameName", f"App {appid}"), stats.get("achievements", [])


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Show Steam achievements sorted by global unlock percentage "
            "(read-only)."
        )
    )
    parser.add_argument(
        "appid",
        nargs="?",
        help="Steam App ID (omit to auto-detect running game)",
    )
    parser.add_argument(
        "--steamid",
        default=os.getenv("STEAM_ID"),
        help="64-bit SteamID (or set STEAM_ID env var)",
    )
    parser.add_argument(
        "--key",
        default=os.getenv("STEAM_API_KEY"),
        help="Steam Web API key (or set STEAM_API_KEY env var)",
    )
    parser.add_argument(
        "--lang", default="english", help="Language (default: english)"
    )
    parser.add_argument(
        "--locked-only",
        action="store_true",
        help="Show only locked achievements",
    )
    parser.add_argument(
        "--unlocked-only",
        action="store_true",
        help="Show only unlocked achievements",
    )
    parser.add_argument(
        "--rarest-first",
        action="store_true",
        help="Sort ascending (rarest at top)",
    )
    parser.add_argument(
        "--limit", type=int, default=0, help="Limit number of rows displayed"
    )
    args = parser.parse_args()

    if not args.steamid or not args.key:
        sys.exit(
            "Error: Provide --steamid and --key, or export STEAM_ID and "
            "STEAM_API_KEY."
        )

    appid = args.appid or get_current_game(args.steamid, args.key)
    if not appid:
        sys.exit(
            "No running Steam game detected (make sure your profile is Public, "
            "or pass an appid)."
        )

    global_pcts = get_global_percentages(appid)
    game_name, achievements = get_player_achievements(
        appid, args.steamid, args.key, args.lang
    )

    if not achievements:
        print(f"No achievements found for {game_name} ({appid}).")
        return

    rows = []
    unlocked_count = 0
    for ach in achievements:
        achieved = bool(ach.get("achieved", 0))
        if achieved:
            unlocked_count += 1
        if args.locked_only and achieved:
            continue
        if args.unlocked_only and not achieved:
            continue
        pct = global_pcts.get(ach["apiname"], 0.0)
        rows.append({
            "achieved": achieved,
            "pct": pct,
            "name": ach.get("name") or ach["apiname"],
            "desc": ach.get("description") or "",
        })

    rows.sort(key=lambda r: r["pct"], reverse=not args.rarest_first)
    if args.limit > 0:
        rows = rows[: args.limit]

    total = len(achievements)
    term_width = shutil.get_terminal_size((100, 20)).columns
    prefix_len = 49
    desc_width = max(25, term_width - prefix_len)

    print(
        f"{game_name} ({appid}) — {unlocked_count}/{total} unlocked "
        f"({unlocked_count / total * 100:.1f}%)"
    )
    print("-" * min(term_width, 100))
    print(f"{'STATUS':<8} {'GLOBAL':>7}  {'ACHIEVEMENT':<32} DESCRIPTION")
    print("-" * min(term_width, 100))
    for r in rows:
        status = "[DONE]" if r["achieved"] else "[    ]"
        name = (r["name"][:29] + "...") if len(r["name"]) > 32 else r["name"]
        desc = r["desc"] if r["desc"] else "(Hidden achievement)"
        wrapped = textwrap.wrap(desc, width=desc_width) or [""]
        print(f"{status:<8} {r['pct']:>6.1f}%  {name:<32} {wrapped[0]}")
        for extra_line in wrapped[1:]:
            print(f"{'':<{prefix_len}}{extra_line}")


if __name__ == "__main__":
    main()
