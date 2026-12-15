# Meters for Rex — AI usage monitor for the Rex terminal

See how close you are to your **Codex and Claude Code usage limits** without leaving [Rex](https://www.superlogical.com/rex) in an easily viewable UI. Meters for Rex is an open-source terminal sidebar for macOS that tracks token usage across OpenAI Codex CLI, Claude Code, Gemini CLI and OpenCode.

The dashboard runs in a split pane beside your work. It reads local usage records every four seconds and makes no external network requests.

[Install](#install) · [Auto-start](#auto-start-in-rex) · [Supported agents](#supported-agents) · [Open the sidebar](#open-the-sidebar) · [Sidebar width](#set-the-sidebar-width) · [Keyboard shortcuts](#keyboard-shortcuts) · [Themes](#themes) · [Customize colors](#customize-colors) · [Add an agent](#add-an-agent) · [Uninstall](#uninstall)

<p align="center">
  <img src="docs/rex-cyn-pink.png" width="350" alt="Meters for Rex running in a Rex pane with the Cyn Pink theme, showing Codex and Claude usage limits, reset times and a runout estimate">
  <br>
  <em>Live Rex sidebar with sample data in Cyn Pink. Press <kbd>u</kbd> to toggle remaining and used percentages. Press <kbd>t</kbd>, <kbd>2</kbd>, then <kbd>Enter</kbd> to try it.</em>
</p>

## What the Rex sidebar shows

- **Rate limits and reset times** for Codex and Claude Code when reported, including five-hour and weekly usage.
- **Runout warnings** with an estimated local time and how long you might have to wait for reset.
- **Context window usage** for the most recently reported Codex and Claude Code sessions.
- **Daily token counts** for all four supported agents, with cached input and hourly activity in taller panes.

After installation, run `rex-meter` at a shell prompt in Rex to open the sidebar. Press **t** to preview themes or **q** to close it.

## Install

Install [Rex for macOS](https://www.superlogical.com/rex) in `/Applications`. The sidebar uses Python 3.9+ at `/usr/bin/python3`, available with the Xcode Command Line Tools. No pip packages are required.

```sh
git clone https://github.com/cyniibun/meters-for-rex.git
cd meters-for-rex
/usr/bin/python3 install.py
```

The installer copies the executable to `~/.local/bin`. If Claude Code is on your PATH or has a settings file and no status line is configured, it backs up any existing settings to `~/.claude/settings.json.before-rex-meter` and adds a [Claude Code status line](https://code.claude.com/docs/en/statusline). Existing status lines are preserved. Use `/usr/bin/python3 install.py --no-hook` to skip this step.

To upgrade a previous release, run `git pull --ff-only` and `/usr/bin/python3 install.py` in the checkout, then close and reopen existing sidebars.

## Auto-start in Rex

**Optional, off by default.** If you use zsh on macOS, you can open the sidebar automatically in new Rex sessions and tabs. After [installing](#install), run this from the `meters-for-rex` checkout.

```sh
/usr/bin/python3 autostart.py enable
```

Open a new Rex tab to try it. Your shell keeps keyboard focus on the left, and the meter uses the rightmost 25% with your saved theme. The hook skips tabs that already have another pane. It leaves existing tabs alone and runs only for interactive shells with `REX_BLOCK` set.

| From the checkout | Action |
| --- | --- |
| `/usr/bin/python3 autostart.py status` | Check whether auto-start is enabled |
| `/usr/bin/python3 autostart.py disable` | Stop opening the sidebar in future tabs |

Press **q** in the meter to close it for just that tab. To open it again manually, run `rex-meter`.

Enabling installs `~/.local/bin/rex-meter-start` and appends a marked block to `~/.zshrc` (or `$ZDOTDIR/.zshrc` if set). The first time, an existing file is backed up as `.zshrc.before-rex-meter` in the same directory. Disabling removes the matching block and helper while preserving other shell edits.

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

The default **75/25 split** keeps the left 75% for your terminal and opens the meter in the right 25%. Your original pane keeps keyboard focus.

### Set the sidebar width

```sh
rex-meter --width 30    # Give the meter 30% of the split
rex-meter --width 25    # Restore the default 75/25 split
```

Use a whole percentage from 1 to 99. If the tab already has a right-hand pane labeled Usage, the command resizes it in place. In a single pane it opens a new meter. **Already split 50/50?** Run `rex-meter` from the right-hand shell. It resizes that pane and runs there without opening a third terminal. **Press `q` to close that entire right-hand pane, including its shell, and return the main pane to full width.** Press `Esc` instead to keep a borrowed shell and restore its original width. The width applies to this split only. Auto-start still uses 25% in new tabs.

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
| `u` or `U` | Toggle remaining and used percentages | — |
| `t` or `T` | Open the picker | — |
| `↑` or `k` | Scroll up | Preview the previous theme |
| `↓` or `j` | Scroll down | Preview the next theme |
| `1`–`5` | — | Preview a built-in theme by number |
| `6`–`9` | — | Preview additional themes by their displayed numbers |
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

Start with any preset and change one color at a time from a shell prompt. Each edit saves immediately and appears on the next refresh. The picker labels the edited palette **custom**. If you already have custom colors you want to keep, export them before switching presets.

```sh
rex-meter theme                       # Show swatches and available colors
rex-meter theme cyn-pink              # Start with the screenshot palette
rex-meter theme set normal '#66FFCC'  # Change the low-usage gauge
rex-meter theme set title '#DAB6FF'   # Change the heading
rex-meter theme export my-mix.json    # Save a copy under a new filename
```

To restore your edits later, run `rex-meter theme import my-mix.json`. To return to the screenshot colors, run `rex-meter theme cyn-pink`.

Use quoted six-digit hex colors. Choose from `background`, `title`, `text`, `divider`, `muted`, `normal`, `warning`, `critical`, `codex`, `claude`, `gemini`, `opencode` and `custom` (the shared color for additional agents). Warning starts at 25% remaining and critical at 10% remaining.

### Save themes in the picker

After editing colors or importing a theme, give the current palette a name to keep it in your local library.

```sh
rex-meter theme save midnight
rex-meter theme list
rex-meter theme midnight
```

Use a unique name with 1–32 lowercase letters, digits, hyphens or underscores, starting with a letter or digit. Saving keeps a copy in `~/.config/rex-meter/themes/` and never overwrites an existing file.

Press **t** to open the picker. The five built-ins come first, followed by saved themes in alphabetical order. Use **↑/↓** or **j/k** to scroll beyond the first nine entries and **Enter** to apply. The list scrolls to keep the selection visible.

### Share a theme

Run `rex-meter theme copy` and paste the result into a message. The recipient copies just the JSON and runs `rex-meter theme paste`. Only color settings are shared. Clipboard commands use macOS's local clipboard.

For a file, send the JSON created by the first command. The recipient runs the second.

```sh
rex-meter theme export my-theme.json
rex-meter theme import my-theme.json
```

Importing, pasting or selecting a preset replaces the active palette at `~/.config/rex-meter/theme.json`. Save or export first to keep a custom palette. The picker includes your active custom palette until you replace it. Run `rex-meter theme default` to reset. Unspecified colors use terminal defaults. The `once` command stays plain text.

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

**Remaining is the default.** Focus the dashboard and press **u** to switch between **Remaining** and **Used**. For example, 20% remaining becomes 80% used. Press **u** again to switch back.

Meters saves this preference in `~/.config/rex-meter/usage-mode` across restarts. Other panes pick it up on refresh. The setting also applies to `rex-meter once`, the theme preview and the next Claude status line update. Token totals, warning thresholds, forecasts and custom JSON input values stay unchanged.

The sidebar checks local files every four seconds. Limits update when the provider reports them. A dash means unavailable or expired. If Claude limits are missing, start a new Claude Code session and send a message on a supported plan.

- **5h / 7d** show the percentage of your allowance remaining or used and the time until reset. Codex shows only reported windows, so a weekly-only limit appears under **7d**. Older logs without durations use the original primary and secondary labels.
- **ctx** shows the percentage of context space remaining or used and reflects the most recently reported session for each tool on this Mac. Codex context is estimated from the latest request.
- **In / out** estimates today's tokens across local sessions since local midnight. Input includes cached tokens. These counts can differ from billing.

Meters reads the local files listed under [Supported agents](#supported-agents). It saves custom snapshots in `~/.config/rex-meter/agents/` and Claude percentages and timestamps in `~/Library/Caches/RexMeter/claude.json`. It makes no external network requests.

### How runout estimates work

**Est. runout** shows when you might reach 0% remaining if your recent pace continues. **Before reset** shows the estimated wait until the limit refreshes. In the screenshot, usage is projected to hit the limit at 00:04 on Tuesday, about 1 hour and 10 minutes before reset.

Meters uses changes in reported percentages, independent of token counts. It needs a reset time, three readings and at least two percentage points of growth in the same window. The five-hour forecast uses up to the last hour with at least five minutes of history. Weekly forecasts use up to 24 hours with at least one hour of history. A drop in usage or a new reset window starts a fresh estimate.

Each limit with a reset time has its own status. The estimate is local and can change with your workload.

| Status | Meaning |
| --- | --- |
| Collecting data | There are too few readings, too little elapsed time or less than two percentage points of change. |
| On track | At the current pace, the limit should reset before you run out. |
| Est. runout | At the current pace, you will likely hit the limit before reset. |
| Awaiting update | The estimate has passed or the last reading is older than 10 minutes for short limits or an hour for weekly limits. |
| Limit reached | The latest reading reports 0% remaining. |

Codex readings come from local session history. Claude Code builds its history as the status line updates. Meters uses response timestamps to ignore older session redraws and keeps the highest reported percentage for each matching reset window. This assumes one Claude account. The desktop app may show newer figures until Claude Code receives another response. Custom limits with reset timestamps build history while the sidebar runs.

## Frequently asked questions

### Is Meters for Rex a terminal plugin?

It’s an independent command-line tool that opens a split pane using the [Rex CLI](https://www.superlogical.com/rex/docs). You can also run `rex-meter live` in an existing macOS terminal pane or `rex-meter once` for a plain-text snapshot.

### Can I monitor multiple AI coding agents at once?

Yes. Run `rex-meter detect` to check which agents Meters found. One sidebar combines their activity across local sessions, even if you use separate Rex tabs. You can also [add another agent](#add-an-agent) with a JSON snapshot.

### Why do I see token counts but no usage limits?

Token totals come from local activity. Account limits require separate data from the provider. For Claude Code, check the [status line setup](#install). For Codex, start a session and wait for a request that reports limits. Gemini CLI and OpenCode currently show token activity only.

## Uninstall

Close the sidebar and run `/usr/bin/python3 install.py remove` from the original checkout. This disables the optional auto-start hook and removes the matching executable and status line, leaving the settings backup, custom snapshots and cache in place.

## Note from dev

Hi, feel free to fork, share your themes and updates. Made this because Rex has become my favorite multiplexer and this has helped with my workflow :)

[MIT license](LICENSE)
