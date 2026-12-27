# Deploy SpriteKeeper on a Sprite — step by step

Only the account owner can do steps 1–3 (sign-up, OAuth consent).
Everything after that is copy-paste.

## 1. Create the Fly.io account (free to start)
- Sign up at fly.io. No card is needed to start: you get $1 of welcome
  credit without one. The Free plan's $5/month starts once a card is
  added — adding a card is optional for a small Hack-mas Sprite, and
  usage beyond credit is what would ever be billed. Stay on Free, keep
  one small Sprite, and watch the usage page.
- Note your organization name.

## 2. Create the Sprite
Install the Fly CLI (`flyctl`), log in, then:

```bash
fly sprites create -o <your-org> spritekeeper
fly sprites console -s spritekeeper
```

## 3. Add the GitHub connector (this is the required connector)
In the Fly.io dashboard: your organization → **Connectors** →
**Add connection** → **GitHub** → approve the OAuth consent screen →
check **Sprite access** includes `spritekeeper` → **Save**.
Never paste a GitHub token into the Sprite; the gateway holds it.

## 4. Put the code on the Sprite and run it
Clone/copy this repo inside the Sprite, then:

```bash
export SPRITEKEEPER_REPOS="owner/repo"   # repos to watch
export SPRITEKEEPER_OWNER="1zeon"
python3 -m app.cli connector   # expect: connected: True
python3 -m app.cli brief       # sanity-check real data
python3 -m app.server          # serves on port 8080 at the Sprite URL
```

## 5. Share + submit (before the deadline)
1. Post the demo (draft in `../SUBMISSION.md`) on X, Bluesky, LinkedIn,
   or Reddit, tagging @flydotio. A short screen recording helps.
2. Make the code repo public.
3. Submit code link + demo link + the two-sentence description via the
   form linked from https://fly.io/hackmas/ .
4. One entry per person. Keep the Sprite alive until judging ends
   (prizes announced Jan 4–7, 2027), then destroy it if you like.
