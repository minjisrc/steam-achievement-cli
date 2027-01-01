# steam-ach-cli

A lightweight, **read-only** Python 3 CLI tool for Linux that tracks your Steam achievement progress in the terminal, sorted by global unlock percentage.

Because it only queries Steam's public HTTP Web API (`GetPlayerSummaries`, `GetPlayerAchievements`, and `GetGlobalAchievementPercentagesForApp`), it never touches game memory or Steamworks write APIs—making it completely safe to run alongside any active game (including multiplayer and VAC-protected titles).

## Features

- **Zero dependencies** — Uses only the Python 3 standard library.
- **Auto-detects your active game** — Omit the App ID to automatically track whatever Steam game you're currently playing.
- **Overall progress header** — Shows `unlocked/total` and completion percentage regardless of filters.
- **Sorted by global rarity** — Most common first by default, or pass `--rarest-first` to flip the order.
- **Wrapped descriptions** — Dynamically wraps achievement descriptions to fit your terminal width.
- **Live tracking friendly** — Pairs cleanly with `watch` in a side terminal or `tmux` pane.

## Example Output

```text
Hades (1145360) — 34/49 unlocked (69.4%)
--------------------------------------------------------------------------------
STATUS    GLOBAL  ACHIEVEMENT                      DESCRIPTION
--------------------------------------------------------------------------------
[    ]     51.2%  To Charon's Credit               Earn a Loyalty Card
[    ]     44.8%  Well Versed                      Complete the 'Minor Prophecies'
                                                   List at the House of Hades
[    ]     27.4%  Harsh Conditions                 Clear a Run with at least 16 Heat
                                                   using the Pact of Punishment
[    ]     11.6%  Skelly's Last Lamentations       (Hidden achievement)
```

> **Note:** Steam's API leaves `description` blank for hidden/secret achievements, which the script displays as `(Hidden achievement)`.

## Prerequisites

1. **Python 3.9+** (`python3 --version`).
2. **Steam Web API key** — Generate one at [steamcommunity.com/dev/apikey](https://steamcommunity.com/dev/apikey) (any domain such as `localhost` works).
3. **64-bit SteamID** — Your 17-digit numeric ID (starts with `7656119...`).
4. **Public Steam privacy settings** — Set both **My Profile** and **Game Details** to **Public** so the Web API can read your achievement status and currently running game.

## Installation

1. **Copy the script to `~/.local/bin` and make it executable:**

   ```bash
   mkdir -p ~/.local/bin
   cp steam_ach.py ~/.local/bin/steam_ach.py
   chmod +x ~/.local/bin/steam_ach.py
   ```

2. **Ensure `~/.local/bin` is on your `PATH`** (add to `~/.bashrc`, or `~/.zshrc` if using Zsh):

   ```bash
   echo $PATH | grep -q "$HOME/.local/bin" || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
   ```

3. **Save your Steam credentials as environment variables** in `~/.bashrc` (or `~/.zshrc`):

   ```bash
   export STEAM_API_KEY="your_api_key_here"
   export STEAM_ID="7656119xxxxxxxxxx"
   ```

4. **Reload your shell configuration:**

   ```bash
   source ~/.bashrc
   ```

## Usage

### Auto-detect your currently running game

```bash
# Show all achievements (most common first)
steam_ach.py

# Show only locked achievements
steam_ach.py --locked-only

# Show the 15 most common locked achievements
steam_ach.py --locked-only --limit 15

# Show the 10 rarest achievements you have unlocked
steam_ach.py --unlocked-only --rarest-first --limit 10
```

### Check a specific game by App ID

```bash
# Team Fortress 2 (440), locked only
steam_ach.py 440 --locked-only

# Rarest first in Spanish, top 20
steam_ach.py 440 --rarest-first --lang spanish --limit 20
```

### Live watch while playing

Run it in a side terminal or `tmux` pane to refresh every 60 seconds:

```bash
watch -n 60 'steam_ach.py --locked-only --limit 20'
```

> Steam briefly caches Web API player achievement data (usually 1–2 minutes after an unlock), so a 30–60 second refresh interval is recommended.

### Pass credentials inline (optional)

```bash
steam_ach.py --steamid 7656119xxxxxxxxxx --key your_api_key_here --locked-only
```

## CLI Options

| Flag | Description |
| :--- | :--- |
| `[appid]` | Optional Steam App ID. Omit to auto-detect the game you are currently playing. |
| `--locked-only` | Show only achievements you have not unlocked yet. |
| `--unlocked-only` | Show only achievements you have already unlocked. |
| `--rarest-first` | Sort ascending (lowest global unlock percentage at the top). |
| `--limit N` | Limit output to the top `N` rows (`0` shows all). |
| `--lang LANG` | Language for achievement names and descriptions (default: `english`). |
| `--steamid ID` | 64-bit SteamID (overrides `STEAM_ID` env var). |
| `--key KEY` | Steam Web API key (overrides `STEAM_API_KEY` env var). |
| `-h`, `--help` | Show help message and exit. |


