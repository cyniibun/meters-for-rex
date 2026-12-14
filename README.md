# Meters for Rex — AI usage monitor for the Rex terminal

See how close you are to your **Codex and Claude Code usage limits** without leaving [Rex](https://www.superlogical.com/rex). Meters for Rex is an open-source terminal sidebar for macOS that tracks token usage across OpenAI Codex CLI, Claude Code, Gemini CLI and OpenCode.

The dashboard runs in a split pane beside your work. It reads local usage records every four seconds and makes no external network requests.

[Install](#install) · [Supported agents](#supported-agents) · [Open the sidebar](#open-the-sidebar) · [Keyboard shortcuts](#keyboard-shortcuts) · [Themes](#themes) · [Add an agent](#add-an-agent) · [Uninstall](#uninstall)

## What the Rex sidebar shows

- **Rate limits and reset times** for Codex and Claude Code when reported, including five-hour and weekly usage.
- **Context window usage** for the most recently reported Codex and Claude Code sessions.
- **Daily token counts** for all four supported agents, with cached input and hourly activity in taller panes.

After installation, run `rex-meter` at a shell prompt in Rex to open the sidebar. Press **t** to preview themes or **q** to close it.

```text
 REX  /  USAGE               14:20
 ─────────────────────────────────
 CODEX                     <1m ago
 5h  ━━━━━──────────────────   22%
     resets in              2h 10m
 7d  ━━━━━━━━━━━────────────   48%
     resets in               4d 3h
 ctx ━━━────────────────────   13%
 In / out               1.20M/32k
 ─────────────────────────────────
 CLAUDE                     2m ago
 5h  ━━━━━━━━━──────────────   39%
     resets in              1h 12m
 7d  ━━━━━━━━━━━━━━━━━━─────   78%
     resets in               2d 5h
 ctx ━━━━━──────────────────   22%
 In / out               2.40M/45k
 ─────────────────────────────────
 GEMINI                     4m ago
 In / out                 820k/18k
 ─────────────────────────────────
 OPENCODE                   8m ago
 In / out                 410k/12k
 ─────────────────────────────────
 Used %          t default  q quit
```

Example values. Bars show **percent used**. They turn yellow at 75% and red at 90%. Taller panes show cached input and hourly token activity.

## Install

Install [Rex for macOS](https://www.superlogical.com/rex) in `/Applications`. The sidebar uses Python 3.9+ at `/usr/bin/python3`, available with the Xcode Command Line Tools. No pip packages are required.

```sh
git clone https://github.com/cyniibun/meters-for-rex.git
cd meters-for-rex
/usr/bin/python3 install.py
```

The installer copies the executable to `~/.local/bin`. If Claude Code is on your PATH or has a settings file and no status line is configured, it backs up any existing settings to `~/.claude/settings.json.before-rex-meter` and adds a [Claude Code status line](https://code.claude.com/docs/en/statusline). Existing status lines are preserved. Use `/usr/bin/python3 install.py --no-hook` to skip this step.

To upgrade a previous release, run `git pull --ff-only` and `/usr/bin/python3 install.py` in the checkout, then close and reopen existing sidebars.

## Supported agents

The installer prints a detection summary. Run `rex-meter detect` anytime to check again. The dashboard also checks your PATH and local data locations on every refresh. You don't need a custom script for these four agents.

| Agent | Automatically displayed | Local source |
| --- | --- | --- |
| Codex | Daily tokens, estimated context and reported limits | `~/.codex/sessions` |
| Claude Code | Daily tokens, plus context and reported limits with the status line | `~/.claude/projects` and the status line |
| Gemini CLI | Daily input, cached and output tokens including thoughts | `~/.gemini/tmp/*/chats/session-*.json` or `.jsonl` |
| OpenCode | Daily input including cache reads and writes, cached reads and output | `~/.local/share/opencode/opencode.db` (SQLite, read-only) |

**Waiting for data** means the executable was found but its local records are missing. Run a session in that agent first. **Ready** means the data location exists, even if there are no messages today. Old records can still appear after an uninstall. Hide a source with `REX_METER_HIDE=opencode rex-meter`.

The readers respect `CODEX_HOME`, `CLAUDE_CONFIG_DIR` and `XDG_DATA_HOME` for their respective sources. If you install Claude Code later, rerun the installer to enable its status line. No agent programs are launched or account credentials requested. Gemini CLI and OpenCode show local activity only. Token counts cannot tell you the remaining account quota.

## Open the sidebar

After installation, open a new or existing Rex session. At the **shell prompt** in the pane you want to work beside, run the following command. If an agent is already running there, use a separate shell pane in that session.

```sh
rex-meter
```

The sidebar opens on the right and keeps your original pane focused. Run the command once in each session where you want a sidebar. No need to reinstall or return to the cloned directory.

If you see `command not found`, use the full path. This works even if `~/.local/bin` isn't on your PATH.

```sh
~/.local/bin/rex-meter
```

### Open in another session

Run `rex session ls` to see your sessions. Replace `My Project` with an existing session label, keeping the quotes for names with spaces.

```sh
rex-meter "My Project"
```

### Other ways to view usage

| Command | What it does |
| --- | --- |
| `rex-meter live` | Show the updating dashboard in the current terminal without opening a split |
| `rex-meter once` | Print one snapshot and return to the shell |

### Close and reopen

Click inside the sidebar or live dashboard and press **q**. To reopen the sidebar, run `rex-meter` again from a Rex shell prompt.

## Keyboard shortcuts

Click inside the sidebar or live dashboard to focus it. To try **Cyn Pink**, press **t**, then **2**, then **Enter**.

| Key | Dashboard | Theme picker |
| --- | --- | --- |
| `t` or `T` | Open the picker | — |
| `↑` or `k` | Scroll up | Preview the previous theme |
| `↓` or `j` | Scroll down | Preview the next theme |
| `1`–`5` | — | Preview a built-in theme by number |
| `6` | — | Preview your current custom palette, if present |
| `Enter` | — | Save the selection and return to the dashboard |
| `Esc` or `q` | Quit the dashboard | Cancel without saving |

Previewing changes only the picker. Saving applies the theme to all open meter panes on their next refresh and keeps it across restarts. If **t** still cycles colors, [upgrade](#install) and reopen the sidebar.

## Themes

| Picker key | Theme | Appearance | Shell command |
| --- | --- | --- | --- |
| `1` | Default | Terminal palette | `rex-meter theme default` |
| `2` | Cyn Pink | Hot pink on black | `rex-meter theme cyn-pink` |
| `3` | Dusk | Lavender and rose for dark terminals | `rex-meter theme dusk` |
| `4` | Ocean | Blue and teal for dark terminals | `rex-meter theme ocean` |
| `5` | Paper | Dark accents for light terminals | `rex-meter theme paper` |

Only Cyn Pink sets its own background. The other presets inherit your terminal background. Run `rex-meter theme set background '#000000'` to give just the sidebar a black background.

### Customize colors

Run these commands at a shell prompt. Other open sidebars pick up changes on their next refresh.

```sh
rex-meter theme                       # Show swatches and available colors
rex-meter theme ocean                 # Apply a preset
rex-meter theme set normal '#66FFCC'  # Change the low-usage gauge
rex-meter theme set title '#DAB6FF'   # Change the heading
```

Use quoted six-digit hex colors. Choose from `background`, `title`, `text`, `divider`, `muted`, `normal`, `warning`, `critical`, `codex`, `claude`, `gemini`, `opencode` and `custom` (the shared color for additional agents). The thresholds stay at 75% and 90%.

### Share a theme

Run `rex-meter theme copy` and paste the result into a message. The recipient copies just the JSON and runs `rex-meter theme paste`. Only color settings are shared. Clipboard commands use macOS's local clipboard.

For a file, send the JSON created by the first command. The recipient runs the second.

```sh
rex-meter theme export my-theme.json
rex-meter theme import my-theme.json
```

Importing, pasting or selecting a preset replaces the active palette at `~/.config/rex-meter/theme.json`. Export first to keep a custom palette. The picker includes your active custom palette until you replace it. Run `rex-meter theme default` to reset. Unspecified colors use terminal defaults. The `once` command stays plain text.

## Add an agent

Pipe a usage snapshot into `rex-meter report`. Try this from the cloned directory after installing.

```sh
rex-meter report "Demo Agent" < examples/usage.json
rex-meter once
rex-meter forget "Demo Agent"
```

The demo uses sample numbers. To keep a real agent updated, have its usage hook or your own script send a fresh snapshot after each response. For example, if a tool emits JSON with a numeric `daily_percent` field, this optional [jq](https://jqlang.org/) adapter reads that JSON from standard input.

```sh
jq '{limits: {Daily: {used: .daily_percent}}}' | rex-meter report "My Agent"
```

Alternatively, write [a JSON file like this one](examples/usage.json) directly to `~/.config/rex-meter/agents/My Agent.json`. Create the directory first. The sidebar picks up new files and changes within four seconds. Each update **replaces** the previous snapshot. Send all the fields you want displayed together.

```json
{"limits": {"Daily": {"used": 42}}, "context": 31}
```

| Field | Meaning |
| --- | --- |
| `limits` | 1–12 named limits. Each needs a numeric `used` percentage (0–100). Optional `resets_at` is Unix time in seconds. |
| `context` | Context used as a percentage (0–100). |
| `today` | Local daily token totals. Include any of `input`, `output`, `cached` as nonnegative integers. Counts disappear after local midnight until updated. |

Supply at least one field. Agent names can be up to 32 characters and limit labels up to 12. Start with an ASCII letter or digit and use letters, digits, spaces, underscores, periods or hyphens. Codex and Claude are reserved agent names.

Only send metrics. The sidebar reads JSON as data and never runs code from the agents directory. Use `rex-meter forget "My Agent"` to delete its snapshot. Stop any external updater first.

A custom snapshot named Gemini or OpenCode takes precedence over its automatic reader. To show only custom agents, launch with `REX_METER_HIDE=codex,claude,gemini,opencode rex-meter`. To hide one built-in, give just its lowercase name.

## What the numbers mean

The sidebar checks local files every four seconds. Limits update when the provider reports them. A dash means unavailable or expired. If Claude limits are missing, start a new Claude Code session and send a message on a supported plan.

- **5h / 7d** show the latest reported account usage and reset countdowns.
- **ctx** reflects the most recently reported session for each tool on this Mac. Codex context is estimated from the latest request.
- **In / out** estimates today's tokens across local sessions since local midnight. Input includes cached tokens. These counts can differ from billing.

Meters reads the local files listed under [Supported agents](#supported-agents). It saves custom snapshots in `~/.config/rex-meter/agents/` and Claude percentages and timestamps in `~/Library/Caches/RexMeter/claude.json`. It makes no external network requests.

## Frequently asked questions

### Is Meters for Rex a terminal plugin?

It’s an independent command-line tool that opens a split pane using the [Rex CLI](https://www.superlogical.com/rex/docs). You can also run `rex-meter live` in an existing macOS terminal pane or `rex-meter once` for a plain-text snapshot.

### Can I monitor multiple AI coding agents at once?

Yes. Run `rex-meter detect` to check which agents Meters found. One sidebar combines their activity across local sessions, even if you use separate Rex tabs. You can also [add another agent](#add-an-agent) with a JSON snapshot.

### Why do I see token counts but no usage limits?

Token totals come from local activity. Account limits require separate data from the provider. For Claude Code, check the [status line setup](#install). For Codex, start a session and wait for a request that reports limits. Gemini CLI and OpenCode currently show token activity only.

## Uninstall

Close the sidebar and run `/usr/bin/python3 install.py remove` from the original checkout. This removes the matching executable and status line, leaving the settings backup, custom snapshots and cache in place.

[MIT license](LICENSE)
