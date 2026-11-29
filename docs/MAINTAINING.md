# Answering issues within a day

A plan for the two maintainers, Yassine Boussoualim and Anes Aissaoui. It only works if both agree to it: edit the commitments below before relying on them.

## The promise
Every new issue, pull request or discussion gets a first human reply **within 24 hours**. It does not have to fix anything: it says that we read it, what we understood, and what happens next.

## How
- **Notifications:** both maintainers "Watch → All activity" on the repository and enable GitHub mobile push.
- **Rota:** Yassine covers Monday, Wednesday, Friday and Sunday; Anes covers Tuesday, Thursday and Saturday. If you are away, say so in the other maintainer's chat the day before.
- **Daily check (10 minutes):** `gh issue list --state open --search "no:assignee"` and the Discussions tab.
- **Triage labels:** `bug`, `enhancement`, `question`, `good first issue`, `help wanted`, `wontfix`. A new issue gets a label in the first reply.
- **Reply templates**
  - *Bug:* "Thanks, we can reproduce / cannot reproduce yet. Can you share the Python version and the exact command? We will look by [day]."
  - *Question:* "Good question. Short answer: ... Longer answer in docs/... Closing as answered; reopen if not."
  - *Out of scope:* "Thanks for the idea. It is outside what this project covers because ... Happy to review a pull request if you want to try."
- **Pull requests:** first review within 24 hours; merge or request changes within 3 days.
- **Security reports** (private advisories): reply within 2 days, see SECURITY.md.

## If we miss a day
Reply anyway with "Sorry for the delay, we are looking at this on [day]". A late honest reply beats silence.

## Launch week (Show HN or a talk)
- The day before: CI green, README checked on a clean clone, keys rotated.
- The first 6 hours after posting: both maintainers online, replies within one hour.
- Keep a list of every question asked twice and turn it into a README or FAQ line.
