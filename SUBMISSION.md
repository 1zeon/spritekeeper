# Hack-mas 2026 submission draft — SpriteKeeper

> Fill in the two links after deploying on a Sprite and posting the demo.
> Do not submit until the Sprite URL and the social post are live.

## Form fields (Google Form linked from fly.io/hackmas)

- **Link to code:** https://github.com/1zeon/spritekeeper
- **Demo link:** https://spritekeeper-cani3.sprites.app
- **What does your agent do? (a sentence or two)**

  SpriteKeeper is a personal agent that lives on a Fly.io Sprite and
  watches my GitHub repos through a Sprites GitHub connector — the token
  never enters the Sprite. It triages open issues and PRs with fully
  explainable scoring, remembers my pins/mutes/dismissals on the
  Sprite's persistent disk, and gives me one calm morning brief; it
  only proposes actions and never posts anything by itself.

## Social post draft (X / Bluesky — post one, tag @flydotio)

> 🧚 Meet SpriteKeeper, my Hack-mas agent living on a @flydotio Sprite.
>
> It watches my GitHub repos through a Sprites connector (token never
> enters the Sprite), triages issues/PRs with explainable scores,
> remembers what I pin/mute/dismiss, and serves one calm morning brief.
> It only proposes — I decide.
>
> Demo: https://spritekeeper-cani3.sprites.app · Code: https://github.com/1zeon/spritekeeper #Hackmas

## Longer post draft (LinkedIn / Reddit)

> **SpriteKeeper — a personal agent that lives on a Fly.io Sprite**
>
> For Fly.io Hack-mas 2026 I built a maintainer's chief-of-staff that
> sleeps on a Sprite and wakes up remembering everything: which repos I
> pinned, which labels I muted, which issues I already dismissed.
>
> It reads GitHub exclusively through a Sprites connector, so the
> credential stays in my Fly.io organization and is injected by the
> gateway — the agent itself holds no token to leak. Every triage score
> comes with plain-language reasons, and the agent is strictly
> human-in-the-loop: it proposes, I approve.
>
> Zero dependencies, Python stdlib only, same code runs locally with
> demo data and on a Sprite with the real connector.
>
> Demo: https://spritekeeper-cani3.sprites.app · Code: https://github.com/1zeon/spritekeeper · @flydotio #Hackmas

## Demo video script (60–90 seconds, optional "bonus points")

1. (0:00) "This is SpriteKeeper. It lives on a Fly.io Sprite — not my laptop."
2. (0:10) Open the Sprite URL; show the ranked list and the
   "GitHub connector: connected" pill.
3. (0:25) Click the top item; read its *Why* line aloud — every point explained.
4. (0:40) Dismiss an item, pin a repo; refresh — scores change, memory stuck.
5. (0:55) Show the morning brief; zoom on "only proposes, you decide".
6. (1:10) Terminal: `python3 -m app.cli connector` — discovery via
   `sprite-env`, no token anywhere in the code. End card with links.
