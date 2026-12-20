# Codex CAD for Autodesk Fusion

Based on [Claude CAD for Fusion](https://github.com/c376huan/claude-cad-fusion360).
The add-in and server keep their Claude CAD names so existing projects and
Claude Code settings continue to work.

An open-source context layer that lets you direct Codex or Claude on CAD work the way a
technical project manager (TPM) directs an engineer: give a clear brief, let
your assistant do the modelling, then review the result with proper tools.

- A **Fusion add-in** gives you the panel, with four tabs: Annotate, Parts,
  Printer and Check.
- A local **Claude CAD MCP server** gives both assistants the context and enforces the
  rules: what you selected, your notes, component dimensions, locks, fits.
- Modelling goes through **Autodesk's official local Fusion MCP**.
- Use **Codex or Claude Code** with your own account. The
  add-in and server make no AI or API calls and hold no keys.

Everything runs on your machine. The full design is in
[docs/CLAUDE_CAD_DESIGN.md](docs/CLAUDE_CAD_DESIGN.md), and the tools and
internals are described in [docs/TOOLS.md](docs/TOOLS.md).

## Quick start

Use a [supported Windows or macOS desktop](https://help.autodesk.com/view/fusion360/ENU/?caas=caas%2Fsfdcarticles%2Fsfdcarticles%2FSystem-requirements-for-Autodesk-Fusion-360.html)
with Fusion, [uv](https://docs.astral.sh/uv/getting-started/installation/) and either
Codex or Claude Code installed. Linux can run server tests. The add-in needs
desktop Fusion and cannot run directly on Linux, a phone or a tablet.

1. [Download the ZIP](https://github.com/c376huan/codex-cad/archive/refs/heads/main.zip)
   and extract it to a permanent folder. Open Terminal or PowerShell there.
2. Run the command below. It installs the locked environment, verifies the
   local tools and prints your add-in folder. No separate Python install is needed.

   ```sh
   uv run --locked --extra fea python setup_check.py
   ```

3. In Fusion, press **Shift+S**, add the printed folder and run **Claude CAD**.
   Turn on **Preferences → General → API → Fusion MCP Server**.
4. Open the extracted project in Codex or Claude Code. Review and approve
   the two local servers. Open a sample design and ask your assistant to
   “Use fusion_status to name the open design without changing it.”

The assistant may send tool results to its provider. Check your account
settings before using private designs. See [Security](SECURITY.md).

## How it works

1. **Brief.** Pick geometry in Fusion (faces, edges, corners or whole
   bodies) and write notes in plain words. All your notes are one neutral
   colour. Mark geometry that must stay exactly as it is as **Don't touch**,
   and space that must stay empty as a **keep-out zone**. The **Markups**
   switch shows everything colour coded on the model, or the plain model.
2. **Plan.** Your assistant reads the brief, colours each note by how it read it
   (name, part fits here, change request, lock, intent, question, fit) and
   tells you its plan. You confirm or correct each reading in the panel.
   Notes not yet done wait in the request queue; done ones move to its
   history. Click anything you named and its name shows on a flag.
3. **Build.** Your assistant makes a working copy and edits only that. Locked geometry
   is refused before an edit and verified after it.
4. **Review.** You get a before/after comparison, automatic checks, a
   checklist against the brief and a decision log. Pin comments to geometry.
5. **Revise.** Approve, or send it back: open comments become the next task.

## Detailed setup

### 1. Install from Git instead of a ZIP

```sh
git clone https://github.com/c376huan/codex-cad.git
cd codex-cad
uv run --locked --extra fea python setup_check.py
```

### 2. Add the add-in to Fusion

1. In Fusion, open **Utilities > Add-Ins** (Shift+S) and the **Add-Ins** tab.
2. Click **+**, then choose the `addin/ClaudeCAD` folder inside your copy.
3. Select **Claude CAD** and click **Run**. Tick **Run on Startup** to load it
   every time Fusion starts.
4. A **Claude CAD** button appears under **Utilities > Add-Ins**. Click it to
   open the panel.

Leave the add-in inside your copy of the repo: it loads its shared code from
`core/`. If you move the folder, remove the add-in from the list and add it
again from the new place.

### 3. Turn on Fusion's own MCP

Both assistants model geometry through Autodesk's official Fusion MCP server.

1. In Fusion, open **Preferences > General > API** and turn on the
   **Fusion MCP Server**. It listens on your computer only, at
   `http://127.0.0.1:27182/mcp`, and needs no sign-in.
2. Both clients include project settings for the same local port.
   If you changed it, update the URL in your client's project file.

Autodesk's guide:
[Connecting to the Fusion MCP Server](https://help.autodesk.com/cloudhelp/ENU/ADSKMCP-FusionDesktopMcp/files/ADSKMCP_FusionDesktopMcp_connecting_to_the_fusion_mcp_server_html.html).

### 4. Open the repo with your assistant

Open the project root in Codex or Claude Code. Review the server entries in
`.codex/config.toml` or `.mcp.json` before trusting the project. Both use
the environment created in step 1. No global registration is needed.
If you already registered Fusion manually, avoid starting a duplicate.

### 5. Check it works

1. Open a design and the Claude CAD panel. **Bridge running** means the
   add-in is ready. It does not indicate which assistant is connected.
2. In the Codex or Claude Code CLI, run `/mcp` and check that both
   **claude-cad** and **fusion** have tools available.
3. Ask "Use fusion_status to name my open design without changing it."

Select geometry, write a note and press **Queue requests**. In your chosen
assistant, say "Check my Claude CAD requests and show me the plan." Both
clients share the same inbox and revision. Use one at a time per design.

### Troubleshooting

- **The panel says "Bridge offline", or your assistant says the add-in is
  not running.** Run the add-in again: Shift+S, select Claude CAD, **Run**.
- **`fusion` will not connect ("connection refused").** Fusion must be open,
  with the Fusion MCP Server turned on and a design open. If it drops, run
  `/mcp` in your CLI and reconnect.
- **`claude-cad` fails to start.** Run `uv run --locked --extra fea python setup_check.py` in your copy of
  the repo, then restart your assistant.
- **Changes do not show after an update, or the button is missing.** Shift+S,
  select Claude CAD, **Stop**, then **Run**.
- **No colours on the model.** Turn **Markups** on at the top of the panel.
- **A different printer.** Pick it in the **Printer** tab. To add one, copy a
  profile in `library/profiles/` and change its values.

### Updating and removing

To update, download a fresh ZIP or run `git pull`, then run `uv run --locked --extra fea python setup_check.py` in your copy, then stop and
run the add-in again and restart your assistant.

To remove: delete Claude CAD from Fusion's Add-Ins list and delete your copy of the repo. Claude CAD's local data (settings,
calibration, your part measurements) is in `~/Library/Application
Support/ClaudeCAD` on macOS and `%APPDATA%\ClaudeCAD` on Windows. Your notes
are stored inside each Fusion design, so they stay with the design and go
with it if you share the file.

## What is in the box

| Area | What you get |
|---|---|
| Notes | Plain-language notes on any geometry, a measure tool, rules on parameters |
| Interpretation | The assistant's reading shown per note with colour, icon and label; confirm, correct or reject |
| Locks and keepouts | Refused before edits, verified after, indirect changes caught, approval needed to override |
| Regions | Rule-based detection (holes, patterns, pockets, bosses, slots, thin walls), assistant suggestions, manual grouping |
| Parts library | Values with their sources; your measurement always wins; 3D view with labelled dimensions; insert as a reference body with keepouts |
| Hardware profile | Fit classes with offsets from the profile, calibration from a measured hole, printability checks |
| Review | Before/after comparison, checks, checklist, pinned comments, decision log, approve or send back |
| Sketches | Rough sketch preserved (locked), refined copy linked with every change explained |
| Analysis | Hand calculations with assumptions shown; local FEA with a built-in solver |
| Adapters | Fusion; build123d (headless, STEP or script); Onshape not implemented |

## Layout

```
addin/      Fusion add-in: panel UI and the Fusion adapter
server/     Claude CAD MCP server (tools for both clients)
core/       CAD-agnostic rules shared by the panel and the server
analysis/   hand calculations and the FEA pipeline
library/    community parts and hardware profiles (public datasheet values)
docs/       design and reference
tests/
```

## Tests

```sh
uv run --all-extras pytest
```

The tests run the real bridge, server tools and rules against an in-memory
model and against build123d geometry. The FEA solver is checked against beam
theory.

## Known limits

- **Desktop integration.** Automated tests use a simulated Fusion host.
  Verify your installation with a sample design before doing real work.
- **Locks depend on the assistant following the workflow.** Modelling goes through
  Autodesk's MCP, which this project cannot intercept. A plan that touches a
  lock is refused, and any change to locked geometry is detected afterwards
  and blocks approval, but the edit itself is not physically prevented.
- **Approve does not merge.** Approving marks the working copy as accepted;
  it does not overwrite your original document.
- **Highlighting is drawn over the model** and leaves your selection alone.
  "Suggested" shows as lighter colour rather than dashed outlines. The
  model-to-panel link follows selection, not mouse hover.
- **Keep-out zones are fixed in space** once made, and are taken from flat
  faces, holes, bodies or typed boxes. Other curved faces are not supported:
  pick a flat face or hole next to the space, or a body that fills it.
- **Comparison is a list** of changed bodies and faces with highlighting, not
  a ghosted overlay of the original.
- **Accessory keepouts are boxes** in model coordinates and do not follow a
  reference body that is moved after it is inserted.
- **Wall and overhang checks cover flat faces only.** Curved walls are not
  measured.
- **FEA is linear, isotropic and static**, on one body. Printed parts are
  anisotropic; treat results as guidance and confirm with a test.
- **Assemblies:** bodies are read in their own component's coordinates.
- **Onshape adapter:** not implemented (metered API; see the design doc).

## Security

Local only, loopback only, no secrets. See [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
