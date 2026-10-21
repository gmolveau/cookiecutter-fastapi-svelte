# Offsite backups: SQLite → Cloudflare R2 with restic

Nightly encrypted backups of the SQLite database go to Cloudflare R2
(object storage) using [restic](https://restic.readthedocs.io/). Alerts run
through [healthchecks.io](https://healthchecks.io) (free tier).

## Overview

1. Local nightly backup: `scripts/backup-sqlite.py` (results in `/home/user/backups`)
2. Offsite nightly backup: `restic` pushes that folder to R2, encrypted client-side
3. Monitoring: two healthchecks.io checks (one per cron job), silence = alarm

## Cloudflare R2 setup

1. Create the bucket: R2 → *Create bucket* → `app-backups`. Keep it private (no r2.dev URL).
2. Create an API token: R2 → *Manage R2 API Tokens* → *Create API Token*
   - Permissions: **Object Read & Write**
   - Scope: **only `app-backups`** (no admin)
3. Write down: Access Key ID, Secret Access Key, endpoint URL
   (`https://<ACCOUNT_ID>.r2.cloudflarestorage.com`).
4. Optional alerts: Settings → storage capacity notifications, and Billing
   → cost threshold notification ($0.50), in case usage ever leaves the free tier.

Free tier: 10 GB storage + ~1M ops/month. With 30 daily copies of one SQLite DB
and ~60 ops/day, usage stays far below — expected cost: $0.

## restic install

```bash
sudo apt-get install restic
```

## Configuration

`/etc/restic-r2.env` (owner root, mode 600):

```bash
export RESTIC_REPOSITORY="s3:https://<ACCOUNT_ID>.r2.cloudflarestorage.com/app-backups/restic"
export AWS_ACCESS_KEY_ID="<ACCESS_KEY_ID>"
export AWS_SECRET_ACCESS_KEY="<SECRET_ACCESS_KEY>"
export RESTIC_PASSWORD="<long random passphrase>"
```

Save `RESTIC_PASSWORD` in a password manager as well: without it the backups
are unrecoverable, by design (encryption).

## First run (manual)

```bash
source /etc/restic-r2.env
restic init
restic backup /home/user/backups --tag sqlite
restic forget --keep-daily 30 --prune
```

Retention: the last 30 daily snapshots are kept; older ones are pruned.
Restic deduplicates, so the R2 footprint stays close to one DB copy + changes,
not 30× storage.

## Cron

User's crontab (`crontab -e`), one line per job:

```
# 03:00 local encrypted copy + integrity check + healthcheck ping
0 3 * * * /path/to/scripts/backup-sqlite.py /path/to/app.db --backup-dir /home/user/backups --retention-days 30 --healthcheck-url https://hc-ping.com/<uuid1> >> /var/log/sqlite-backup.log 2>&1

```

Root's crontab (`sudo crontab -e`), one line per job:

```
# 04:00 restic push to R2 + retention + healthcheck ping
0 4 * * * . /etc/restic-r2.env && restic backup /home/user/backups --tag sqlite && restic forget --keep-daily 30 --prune && curl -fsS https://hc-ping.com/<uuid2> # restic-db-backup
```

healthchecks.io: create two checks, Period = 1 day (25h) + grace 1h, email
alerts on. `<uuid1>` = check for job 1, `<uuid2>` = check for job 2.

## Verification

```bash
# List snapshots (newest must be < 26h old)
source /etc/restic-r2.env && restic snapshots --compact

# Repository integrity (fast)
restic check

# Deep check (spot-verify 5% of data, decrypt + hash)
restic check --read-data-subset=5%

# Restore drill (do it once now, and after any config change)
restic restore latest --target /tmp/restoretest
sqlite3 /tmp/restoretest/home/user/backups/app-<date>.db "PRAGMA integrity_check;"

# Storage size vs the 10 GB free tier
restic stats --mode restore-size latest
```

Alerting model: both healthchecks.io checks turn red if their cron went silent
(missed job, dead VPS, restic stuck). The SQLite step also pings `/fail` on
backup error; the restic one relies on `curl` staying silent (a failed
`restic`/`curl` chain produces no ping → the check turns red).

## Recovery (the part that matters when it's on fire)

Restic verifications happening periodically on a quiet VPS:

```bash
# Anything exists and repo is sound
source /etc/restic-r2.env && restic check --read-data-subset=5%

# Node-specific: repository + files reachable
restic list snapshots | tail
```

Full restore procedure on a fresh machine (assumes the API token + passphrase
that are in a password manager):

```bash
# same env vars; then
restic restore latest --target /restore
sqlite3 /restore/<path to db> "PRAGMA integrity_check;"   # then swap into the app
```

## Files of note

- `scripts/backup-sqlite.py` — local encrypted-at-rest source of truth
  (backup, `PRAGMA integrity_check`, retention, healthcheck ping)
- `/etc/restic-r2.env` — creds (root:600)
- `/var/log/sqlite-backup.log` — local backup log (pre-create with
  `install -o <user> -g <user> -m 644 /dev/null <file>`)
