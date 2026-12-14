# Meters for Rex

A small terminal sidebar for [Rex](https://www.superlogical.com/rex/docs) on macOS. See usage for Codex, Claude Code and custom agents side by side with your work.

[Install](#install) · [Open the sidebar](#open-the-sidebar) · [Add an agent](#add-an-agent) · [Uninstall](#uninstall)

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
 Used %                     q quit
```

Example values. Bars show **percent used**. They turn yellow at 75% and red at 90%. Taller panes show cached input and hourly token activity.

## Install

You'll need Rex in /Applications, Python 3.9+ at /usr/bin/python3 (available with the Xcode Command Line Tools). Claude Code is optional. No pip packages required.

```sh
git clone https://github.com/cyniibun/meters-for-rex.git
cd meters-for-rex
/usr/bin/python3 install.py
```

The installer copies the executable to `~/.local/bin`. If Claude settings exist and no status line is configured, it backs them up to `~/.claude/settings.json.before-rex-meter` and adds a [Claude Code status line](https://code.claude.com/docs/en/statusline). Existing status lines are preserved. Use `/usr/bin/python3 install.py --no-hook` to skip this step.

To upgrade the original release, run `git pull --ff-only` and `/usr/bin/python3 install.py` in the checkout, then close and reopen existing sidebars.

## Open the sidebar

After installation, open a new or existing Rex session. At the **shell prompt** in the pane you want to work beside, run the following command. If Codex or Claude Code is already running there, use a separate shell pane in that session.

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

Press **j** to scroll down and **k** to scroll up when the list exceeds the pane. To show only custom agents, launch with `REX_METER_HIDE=codex,claude rex-meter`. To hide one built-in, give just its lowercase name.

## What the numbers mean

The sidebar checks local files every four seconds. Limits update when the provider reports them. A dash means unavailable or expired. If Claude limits are missing, start a new Claude Code session and send a message on a supported plan.

- **5h / 7d** show the latest reported account usage and reset countdowns.
- **ctx** reflects the most recently reported session for each tool on this Mac. Codex context is estimated from the latest request.
- **In / out** estimates today's tokens across local sessions since local midnight. Input includes cached tokens. These counts can differ from billing.

The script reads local session logs in ~/.codex/sessions and ~/.claude/projects. It saves custom snapshots in `~/.config/rex-meter/agents/` and Claude percentages and timestamps in ~/Library/Caches/RexMeter/claude.json. It makes no external network requests.

## Uninstall

Close the sidebar and run `/usr/bin/python3 install.py remove` from the original checkout. This removes the matching executable and status line, leaving the settings backup, custom snapshots and cache in place.

[MIT license](LICENSE)
