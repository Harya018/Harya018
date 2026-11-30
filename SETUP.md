# Profile README — Setup Guide

How to get this profile README live on <https://github.com/Harya018>, from an empty repository to every animation working.

## What's in this repo

```
README.md                          the profile page
assets/                            custom animated SVGs (made by scripts/generate_assets.py)
  about.svg                        terminal "whoami" + neural-net animation
  experience.svg                   Razorpay timeline card + agent loop orbit
  project-checkout.svg             Bounded Agentic Checkout flow animation
  project-varsha.svg               rain + risk-curve animation
  project-jeeva-raksha.svg         dispatch radar animation
  headers/*.svg                    animated section header bars
scripts/
  generate_assets.py               regenerates everything in assets/
  activity_graph.py                builds generated/activity-graph.svg (run by CI)
.github/
  profile-3d-contrib.json          colour theme for the 3D contribution graph
  workflows/snake.yml              contribution snake → `output` branch, every 12 h
  workflows/profile-graphs.yml     3D graph + activity graph → main, daily
generated/                         created by CI (activity graph)
profile-3d-contrib/                created by CI (3D graph)
```

## Where each animation comes from

| Animation | Source | Needs setup? |
|---|---|---|
| Waving header and footer | capsule-render.vercel.app | No |
| Typing intro | readme-typing-svg.demolab.com | No |
| Section headers, about, experience, project cards | `assets/*.svg` in this repo | No |
| Skill icons | skillicons.dev | No |
| Stats card and top languages | github-readme-stats.vercel.app | No |
| Streak | streak-stats.demolab.com | No |
| Profile view counter | komarev.com | No |
| Activity graph | `generated/activity-graph.svg` | **Yes:** `profile-graphs.yml` |
| 3D contribution graph | `profile-3d-contrib/profile-customize.svg` | **Yes:** `profile-graphs.yml` |
| Contribution snake | `output` branch | **Yes:** `snake.yml` |

## Step 1: The profile repository

A repository named exactly like your username is shown on your profile. **`Harya018/Harya018` already exists and is public**, so skip to Step 2.

(For a fresh account: GitHub → **New repository** → name it `Harya018`, set it to **Public**, tick **Add a README file**, then **Create**.)

## Step 2: Fill in the two placeholders

In `README.md`, search for `TODO` and replace:

- `https://www.linkedin.com/in/your-linkedin-handle/` → your LinkedIn URL
- `mailto:your.email@example.com` → the email you want to show publicly

The portfolio badge already points to `https://haryadev.netlify.app/`, the website set on your GitHub profile. If you'd rather link `https://harya-ecru.vercel.app`, change it there.

## Step 3: Push the files

This folder is already a git repository connected to `https://github.com/Harya018/Harya018.git`, with the existing README as its base. From the folder, run:

```bash
git add -A
git commit -m "feat: premium animated profile README"
git push -u origin main
```

To do it by hand in a fresh clone instead:

```bash
git clone https://github.com/Harya018/Harya018.git
# copy README.md, SETUP.md, assets/, scripts/ and .github/ into the clone
cd Harya018
git add -A && git commit -m "feat: premium animated profile README" && git push
```

## Step 4: Allow GitHub Actions to write to the repo

No secrets are needed. Both workflows use the built-in `GITHUB_TOKEN` and declare `permissions: contents: write`. Check these two settings once:

1. Repo → **Settings → Actions → General**
2. Under **Actions permissions**, select **Allow all actions and reusable workflows**.
3. Under **Workflow permissions**, select **Read and write permissions** → **Save**.

## Step 5: Run the workflows

Pushing in Step 3 starts both workflows automatically. To start them by hand:

1. Open the repo's **Actions** tab. If GitHub shows a banner asking to enable workflows, click **I understand my workflows, go ahead and enable them**.
2. Select **Generate Contribution Snake** → **Run workflow** → **Run workflow**.
3. Select **Generate Profile Graphs** → **Run workflow** → **Run workflow**.
4. Wait for both runs to show a green ✓ (about 1–2 minutes).

After that they run on their own: the snake every 12 hours and the graphs daily at 02:00 IST.

> GitHub pauses scheduled workflows in a repository after 60 days without any activity there. If that happens, open Actions and click **Enable workflow** again, or push any commit.

## Step 6: Count your private work (recommended)

Most of your recent commits are in private repositories, so right now the public graphs barely see them (4 public contributions in the last 31 days). To count them:

**Profile settings:** Avatar → **Settings → Public profile → Contributions & activity** → tick **Include private contributions on my profile**. This feeds the snake, streak, 3D graph and activity graph with *counts* only; no private repo names or code are exposed.

**Optional, for the 3D graph:** create a fine-grained personal access token (**Settings → Developer settings → Personal access tokens**) with read-only access, add it under **Repo → Settings → Secrets and variables → Actions → New repository secret** as `PROFILE_TOKEN` (secret names can't start with `GITHUB_`), then change the 3D step in `profile-graphs.yml` to:

```yaml
GITHUB_TOKEN: ${{ secrets.PROFILE_TOKEN }}
```

## Step 7: Check every animation

Open <https://github.com/Harya018> (not the repo page) and check:

- [ ] **Header**: the gradient wave fades in with your name.
- [ ] **Typing**: five lines cycle, from "AI & ML Engineer" to "Exploring Agentic AI".
- [ ] **Section headers**: a light sweeps across each bar and the cyan marker pulses.
- [ ] **Whoami**: the terminal types `whoami` and `cat profile.yaml`, lines appear one by one, the cursor blinks, and pulses travel through the neural net.
- [ ] **Experience**: rings ripple from the timeline node, the bullets slide in, and dots orbit the agent loop.
- [ ] **Bounded Agentic Checkout**: offer and counter packets pass between the agents, the deal reaches the Policy Gate (VALIDATING → APPROVED), then goes to Razorpay (AUTHORIZED) and the Audit Log.
- [ ] **VARSHA**: rain falls, the risk curve draws itself and crosses the trigger line, and the claim event pings.
- [ ] **Jeeva Raksha**: the radar sweeps, and the HIGH / CRITICAL / LOW incidents ping with dispatch lines.
- [ ] **Stats, top languages and streak**: all three cards show numbers.
- [ ] **Activity graph**: the line draws itself and a scanner sweeps across it.
- [ ] **3D graph**: the bars grow in.
- [ ] **Snake**: it eats your contribution grid. It is cyan in dark mode and uses the default colours in light mode.
- [ ] **Footer**: the wave twinkles, and the profile-view counter shows a number.

If something looks wrong:

| Symptom | Fix |
|---|---|
| Snake, 3D graph or activity graph is a broken image | The workflow hasn't finished yet, or failed. Check the Actions tab, then redo Steps 4–5. |
| An old version keeps showing | GitHub caches images for a few minutes. Hard-refresh (Ctrl+F5). |
| Stats or top-languages card is blank or shows an error | The shared public server is rate-limited. Deploy your own copy: fork `anuraghazra/github-readme-stats`, import it at vercel.com, add a `PAT_1` environment variable (a GitHub token), then replace `github-readme-stats.vercel.app` in `README.md` with your deployment's domain. |
| Streak card shows an error | It usually recovers within minutes. To avoid relying on the shared server, self-host `DenverCoder1/github-readme-streak-stats` the same way. |
| Animations don't move | Some browsers pause SVG animations when you have "reduce motion" turned on. Open the image in a new tab to check. |

## Changing the custom graphics

Edit the text or colours at the top of `scripts/generate_assets.py` (the `C` palette, `ABOUT_PROFILE`, `EXPERIENCE` and the project functions), then:

```bash
python scripts/generate_assets.py
git add assets && git commit -m "chore: refresh profile graphics" && git push
```

The graphics need no external fonts or scripts, so they render the same everywhere GitHub shows images.
