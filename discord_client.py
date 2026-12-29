"""
Posts a short message into a Discord channel via a webhook - no bot, no
Discord app needed. Uses only the Python standard library (urllib).

To get a webhook URL: in Discord, go to the target channel's Settings ->
Integrations -> Webhooks -> New Webhook, then copy its URL. Keep that URL
secret - anyone with it can post into that channel.
"""
import json
import re
import urllib.request

from awards import goon_prize


def post_message(webhook_url, content, username=None, mentions=True):
    """Posts a single message. Discord caps messages at 2000 characters -
    this doesn't chunk long text, so keep messages short (a headline +
    a link works well) and put the full recap on the webpage instead.
    username overrides the webhook's display name; mentions=False stops
    "@everyone" or "@someone" in the text from pinging anyone."""
    payload = {"content": content}
    if username:
        payload["username"] = username
    if not mentions:
        payload["allowed_mentions"] = {"parse": []}
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=body,
        headers={
            "Content-Type": "application/json",
            # Discord's Cloudflare front-end blocks requests carrying
            # Python's default "Python-urllib/x.x" user agent with a 403 -
            # a real-looking user agent fixes it.
            "User-Agent": "Mozilla/5.0 (compatible; GooncocksRecapBot/1.0)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        resp.read()


def _md(text):
    """Plain text for Discord: markdown characters escaped, so a team name
    like "*Goon_Squad*" shows as typed."""
    return re.sub(r"([\\*_~`|>#\[\]()@:-])", r"\\\1", str(text or ""))


def _who(award):
    """'Will (Team Name)', or just the team name if the manager isn't known."""
    team = f"*{_md(award['team'])}*"
    return f"**{_md(award['manager'])}** ({team})" if award.get("manager") else f"**{_md(award['team'])}**"


def build_teaser(week, awards, page_url=None):
    """A short, shareable message for the chat - the two headline awards,
    each on its own lines, plus a link to the full recap page, not the
    whole recap dumped as text."""
    g = awards["goon"]
    c = awards["cock"]
    prize = f" · +${goon_prize(week)}" if goon_prize(week) else ""  # no weekly money in the playoffs
    parts = [
        f"🦚 **Gooncocks · Week {week} Recap**",
        f"🏆 **Goon of the Week**\n{_who(g)}\n{g['score']:.2f} pts{prize}",
        f"🐓 **Cock of the Week**\n{_who(c)}\n{c['score']:.2f} pts",
    ]
    if page_url:
        parts.append(f"Full recap:\n{page_url}")
    return "\n\n".join(parts)
