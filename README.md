# 🧚 SpriteKeeper

**A personal agent that lives on a Fly.io Sprite, watches your GitHub
repos through a Sprites connector, remembers what *you* care about, and
hands you one calm morning brief.**

Built for [Fly.io Hack-mas 2026](https://fly.io/hackmas/) — a personal
agent that runs on a Sprite and uses at least one Sprites connector.

## Why it exists

Maintainers don't drown in issues; they drown in *deciding what matters*.
SpriteKeeper sleeps on your Sprite (disk intact, bill near zero), wakes
when you open it, triages every open issue and pull request across your
repos, and explains — in plain language — why each item scored the way
it did. It **only proposes**: it never posts, closes, or labels anything
on GitHub. You approve, dismiss, pin, or mute, and it remembers your
choices on the Sprite's persistent disk for next time.

## How the connector is used (the important part)

The GitHub credential never enters the Sprite. On a Sprite,
`app/connector.py`:

1. Discovers the connector with the documented Sprites 2 flow:
   `sprite-env connectors find github --json`
   (or a `SPRITES_GATEWAY_BASE_URL` override).
2. Calls `connector.gateway_base_url + /repos/<owner>/<repo>/issues`
   with **no `Authorization` header** — the Sprites gateway identifies
   the calling Sprite and injects the organization-held credential.
3. Falls back to bundled demo data when no connector is present, so the
   exact same code is runnable and testable anywhere.

A prompt-injected agent, or code the agent runs, cannot leak a token it
never had. That is the whole point of connectors, and SpriteKeeper is
built around it.

## Run it locally (zero dependencies, Python 3.10+)

```bash
python3 -m app.server          # http://127.0.0.1:8080  (demo data)
python3 -m app.cli demo        # ranked triage in the terminal
python3 -m app.cli brief       # Markdown morning brief
python3 -m app.cli connector   # connector discovery status
python3 -m unittest discover -s tests -v
```

## Run it on a Sprite

```bash
# On your machine (Fly CLI installed, logged in):
fly sprites create -o <your-org> spritekeeper
fly sprites console -s spritekeeper

# Inside the Sprite, after copying/cloning this repo there:
export SPRITEKEEPER_REPOS="owner/repo,owner/other-repo"
export SPRITEKEEPER_OWNER="your-name"
python3 -m app.server          # reachable at the Sprite's HTTPS URL
```

Before that, add the **GitHub connector** in the Fly.io dashboard
(organization → Connectors → Add connection → GitHub, approve OAuth,
check *Sprite access* for this Sprite, Save). No token is ever pasted
into the Sprite. Full step-by-step: [`docs/DEPLOY_ON_SPRITE.md`](docs/DEPLOY_ON_SPRITE.md).

## What it remembers

`data/memory.json` on the Sprite disk: dismissed items, approved items,
pinned repos (+15), muted labels (−30). Restart or sleep the Sprite and
your preferences are still there — that's what makes it *personal*.

## Scoring, explained

Base 10, then: urgent language (outage/security/crash…) +35,
high-severity label +25, pull request waiting +12, active discussion
up to +15, waiting time up to +10, pinned repo +15, muted label −30,
support-question shape −8. Every point ships with a human-readable
reason in the UI, the CLI, and the brief. No black box.

## Layout

```
app/agent.py      triage scoring, persistent memory, morning brief
app/connector.py  Sprites GitHub-connector discovery + gateway calls
app/server.py     zero-dependency web UI + JSON API (port 8080)
app/cli.py        terminal demo / brief / connector check
static/index.html dashboard
data/demo_items.json  offline demo data (same shape as GitHub issues)
tests/            unittest suite
SUBMISSION.md     Hack-mas submission + social post drafts
```

## License

MIT. Built during Hack-mas 2026 with AI assistance, as the rules allow.
