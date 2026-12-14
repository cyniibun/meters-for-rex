# Meters for Rex

A small terminal sidebar for [Rex](https://www.superlogical.com/rex/docs) on macOS. See Codex and Claude Code usage side by side with your work.

[Install](#install) · [Open the sidebar](#open-the-sidebar) · [Uninstall](#uninstall)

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

You'll need Rex in /Applications, Python 3.9+ at /usr/bin/python3 (available with the Xcode Command Line Tools), and Claude Code with an existing ~/.claude/settings.json for the installer. No pip packages required.

```sh
git clone https://github.com/cyniibun/meters-for-rex.git
cd meters-for-rex
/usr/bin/python3 install.py
```

The installer copies the executable to ~/.local/bin, backs up Claude's settings to ~/.claude/settings.json.before-rex-meter and adds a [Claude Code status line](https://code.claude.com/docs/en/statusline). It stops if you already have a different status line.

For Codex only, or to keep an existing Claude status line, skip install.py and run `./rex-meter` from the cloned directory. Claude token counts still work when local logs exist, but its limits require the status line.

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

## What the numbers mean

The sidebar checks local files every four seconds. Limits update when the provider reports them. A dash means unavailable or expired. If Claude limits are missing, start a new Claude Code session and send a message on a supported plan.

- **5h / 7d** show the latest reported account usage and reset countdowns.
- **ctx** reflects the most recently reported session for each tool on this Mac. Codex context is estimated from the latest request.
- **In / out** estimates today's tokens across local sessions since local midnight. Input includes cached tokens. These counts can differ from billing.

The script reads local session logs in ~/.codex/sessions and ~/.claude/projects. It saves only Claude percentages and timestamps in ~/Library/Caches/RexMeter/claude.json. It makes no external network requests.

## Uninstall

Close the sidebar and run `/usr/bin/python3 install.py remove` from the original checkout. This removes the matching executable and status line, leaving the settings backup and cache in place.

[MIT license](LICENSE)
