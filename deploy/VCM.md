# Deploy PortfolioLab on Duke VCM (FinTech 512)

I cannot SSH into your VM or click vcm.duke.edu for you. This file matches the course **Linux Survival Guide** pattern: **Ubuntu Server 24.04**, **Python venv + pip**, **systemd** for auto-start after reboot, **browser on port 5000**.

**OS version:** Prefer **Ubuntu Server 24.04 (Noble)** when VCM lists it (e.g. under **Everything / Linux**) — matches the slides (Python **3.12**). If you only see **22.04 (Jammy)** under “Most Popular,” that still works; use the **22.04** `apt` line in section 2 below.

---

## 中文：除了 NetID（cg402）我还需要你提供什么？

你的 **NetID = 登录用户名**（例如 `cg402`）。SSH 还需要 **虚拟机的主机名**，这是你在 [vcm.duke.edu](https://vcm.duke.edu/) 订好机器后页面上显示的，例如：

- `vcm-46842.vm.duke.edu`，或  
- 你们在 VCM 里创建的 **Alias**，例如 `something.colab.duke.edu`

登录命令形如：

```bash
ssh cg402@<上面这一整段主机名>
```

**请把 `<主机名>` 发给我或自己替换进命令**——我无法从 NetID 猜出你的 VM 编号。

**还建议确认（可选但有用）：**

| 项目 | 说明 |
|------|------|
| GitLab 仓库 HTTPS/SSH 地址 | VM 上 `git clone` 用 |
| 要部署的分支名 | 例如 `main` 或 `mrs177/v2-live-trade` |
| 代码目录 | 下文默认 `/home/cg402/portfoliolab`，若不同要改 systemd 里的路径 |

**PDF 里“单独 service 用户 + /opt/service”**：课设可以简化为用 **cg402 自己的 home** 跑服务（与 `portfoliolab.service.cg402.example` 一致）。若要完全照幻灯片用 `serviceuser` + `/opt/service`，需要你在 VM 上额外 `sudo adduser` 并改 `User=` / 路径。

---

## 1. On your laptop: SSH

```bash
ssh cg402@YOUR_VM_HOSTNAME.vm.duke.edu
# or: ssh cg402@your-alias.colab.duke.edu
```

Optional: upload SSH public key via Duke IDMS (see course slides) before relying on keys.

---

## 2. On the VM: OS packages

Per **Linux Survival Guide** — use the block that matches your VM.

**Ubuntu 24.04 (Noble)** — default Python is **3.12** (recommended):

```bash
sudo apt update
sudo apt install -y python3-pip python3.12-venv
```

**Ubuntu 22.04 (Jammy)** — default Python is **3.10** (if that is all you can reserve):

```bash
sudo apt update
sudo apt install -y python3-pip python3.10-venv
```

Either way, create the venv with `python3 -m venv .venv` (uses the default `python3` on that VM).

---

## 3. Clone app and virtualenv

Default path used in `portfoliolab.service.cg402.example`:

```bash
cd ~
git clone <YOUR_GITLAB_URL> portfoliolab
cd ~/portfoliolab
git checkout <YOUR_BRANCH>   # if not main
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 4. Environment file

```bash
cp .env.example .env
nano .env
```

Set at least:

- `SECRET_KEY` — long random string (not the dev default)  
- `DATABASE_PATH` — e.g. `data/portfoliolab.db`  
- `ALPHAVANTAGE_API_KEY` — optional but useful  

```bash
mkdir -p data
```

Never commit `.env`.

---

## 5. Smoke test (gunicorn)

```bash
cd ~/portfoliolab
source .venv/bin/activate
gunicorn --bind 0.0.0.0:5000 --workers 2 run:app
```

From your browser (course slide style):

`http://YOUR_VM_HOSTNAME.vm.duke.edu:5000/`  
(or `http://your-alias.colab.duke.edu:5000/`)

Stop gunicorn with Ctrl+C when done.

---

## 6. systemd (auto-start on reboot — dev plan Week 1)

Copy the **example that already uses NetID `cg402` and port 5000**:

```bash
cd ~/portfoliolab
sudo cp deploy/portfoliolab.service.cg402.example /etc/systemd/system/portfoliolab.service
```

If your clone path is **not** `/home/cg402/portfoliolab`, edit the unit first:

```bash
sudo nano /etc/systemd/system/portfoliolab.service
```

Then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable portfoliolab
sudo systemctl start portfoliolab
sudo systemctl status portfoliolab
```

**Reboot test (course requirement):** `sudo reboot`, log back in, `sudo systemctl status portfoliolab` — should be **active**.

Logs:

```bash
journalctl -u portfoliolab -e
# or: sudo tail -f /var/log/syslog
```

---

## 7. Team members on the same VM

Follow the course repo:

`git clone https://gitlab.oit.duke.edu/devil-ops/users` → `sudo ./install.sh -u <UID> <netid>`  
and shared group: `sudo addgroup …`, `sudo usermod -a -G …` (see **Linux Survival Guide** slides).

---

## 8. After each deploy

```bash
cd ~/portfoliolab && git pull && sudo systemctl restart portfoliolab
```

---

## 9. Automatic deploy from GitLab CI to VCM

This repo ships a deploy job in **`.gitlab-ci.yml`** plus a remote helper
script **`deploy/deploy-vcm-from-ci.sh`**. Once the one-time setup below is
done, every push to **`main`** will:

1. run the unittest suite (stage `test`),
2. SSH from GitLab's shared Docker runner to your VCM (stage `deploy_vcm`),
3. `git pull --ff-only` the configured branch on the VM,
4. `pip install -r requirements.txt` inside the VM's existing `.venv`,
5. `sudo -n systemctl restart portfoliolab`, and
6. `curl http://127.0.0.1:5000` as a health check (retries for up to 30s so
   gunicorn has time to bind the port).

The job is **skipped** on branches other than `main`, and on pushes where the
CI/CD variables below are not set, so forks won't try to deploy.

### 9.1 Prerequisites on the VM

Before enabling CI deploys, make sure the app **already runs manually** via
systemd (sections 1–6 above). CI only pulls + restarts; it does not bootstrap
a fresh VM. Specifically you need:

- `/home/cg402/portfoliolab/` checked out from the GitLab repo, with a
  working `.venv/` and `.env`,
- `portfoliolab.service` installed under `/etc/systemd/system/` and enabled,
- `cg402` able to `git pull` non-interactively (see 9.5).

### 9.2 One-time VM setup — passwordless sudo for the two systemctl calls

The CI job runs two commands via `sudo -n` on the VM:

```
sudo -n /usr/bin/systemctl restart portfoliolab
sudo -n /usr/bin/systemctl status portfoliolab --no-pager
```

`sudo -n` means "fail immediately if you would have to prompt for a password",
so these must be allowed without a password. Run the helper:

```bash
cd ~/portfoliolab
chmod +x deploy/install-ci-sudoers.sh
./deploy/install-ci-sudoers.sh
```

That installs `/etc/sudoers.d/portfoliolab-ci` (mode `0440`) with exactly
three `NOPASSWD` rules — nothing broader.

**⚠️ Common pitfall (hit on this VM, 2026-04-20):** if `/etc/sudoers` already
contains a blanket line such as

```
cg402 ALL=(ALL) ALL
```

placed **after** the `@includedir /etc/sudoers.d` directive, that rule will
be matched **last** and will **shadow** the `NOPASSWD` rules from
`sudoers.d/`. Symptom: `sudo -l -U cg402` lists `(ALL) ALL` at the bottom,
and `sudo -n /usr/bin/systemctl restart portfoliolab` still prints
`sudo: a password is required`, even though `visudo -cf` says `parsed OK`.

Verify with:

```bash
sudo -l -U cg402
sudo grep -RHn cg402 /etc/sudoers /etc/sudoers.d/
```

If you see `(ALL) ALL` listed **after** the three `NOPASSWD` lines in
`sudo -l`, fix it by running `sudo visudo` and appending the three rules to
the **end** of `/etc/sudoers` itself (after the existing blanket line):

```
cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl restart portfoliolab
cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl status portfoliolab
cg402 ALL=(root) NOPASSWD: /usr/bin/systemctl status portfoliolab --no-pager
```

Then re-check:

```bash
sudo -k
sudo -n /usr/bin/systemctl restart portfoliolab   # must not prompt
```

### 9.3 One-time GitLab CI/CD variables

In **GitLab → Settings → CI/CD → Variables**, add:

| Variable | Example value | Notes |
|----------|---------------|-------|
| `VCM_HOST` | `vcm-53060.vm.duke.edu` | Public hostname of your VCM. |
| `VCM_USER` | `cg402` | NetID = Linux user on the VM. |
| `VCM_SSH_PRIVATE_KEY_B64` | *(base64 of an ed25519 private key)* | See 9.4. **Masked + Protected.** Type: **Variable** (not *File*). |
| `VCM_APP_DIR` | `/home/cg402/portfoliolab` | Optional; default matches this repo. |
| `VCM_DEPLOY_BRANCH` | `main` | Optional; default is `main`. |

> The private-key variable is stored **base64-encoded** because GitLab masks
> and re-escapes raw multi-line secrets in ways that corrupt PEM newlines.
> The CI job decodes it back with `base64 -d` before writing
> `~/.ssh/id_ed25519`.

### 9.4 SSH deploy key — generate, install, encode

Do this **on your laptop**, not on the VM.

**1) Generate a dedicated, password-less ed25519 key** (password-less is
required so CI can use it unattended):

```bash
ssh-keygen -t ed25519 -f ~/.ssh/vcm_gitlab_ci -N "" -C "gitlab-ci-vcm-nopass"
```

**2) Install the public half on the VM** so `cg402` accepts it:

```bash
cat ~/.ssh/vcm_gitlab_ci.pub | ssh cg402@vcm-53060.vm.duke.edu \
  'mkdir -p ~/.ssh && chmod 700 ~/.ssh \
   && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys'
```

Verify from your laptop:

```bash
ssh -i ~/.ssh/vcm_gitlab_ci -o IdentitiesOnly=yes cg402@vcm-53060.vm.duke.edu 'hostname'
# expected: vcm-53060
```

**3) Base64-encode the private key** and paste into the GitLab variable
`VCM_SSH_PRIVATE_KEY_B64`:

```bash
base64 -i ~/.ssh/vcm_gitlab_ci | pbcopy   # macOS: now on clipboard
# Linux:     base64 -w 0 ~/.ssh/vcm_gitlab_ci | xclip -selection clipboard
```

Paste as a single long line into GitLab → **Add variable**:

- Key: `VCM_SSH_PRIVATE_KEY_B64`
- Value: the base64 blob
- Type: **Variable**
- Flags: **Masked** ✅ **Protected** ✅
- Environments: `All` (or just `main` if your pipeline is protected)

### 9.5 Git auth on the VM

The CI job runs `git pull` **as `cg402` on the VM**, not over the CI runner's
SSH key. So the VM itself must be able to pull non-interactively. Easiest
options:

- **Public repo over HTTPS** (course default): nothing to do.
- **Private repo via a VM-local SSH deploy key**: `ssh-keygen` on the VM,
  add that public key as a *Deploy Key* on the GitLab project (read-only),
  and set the repo's `origin` to the `git@gitlab.oit.duke.edu:…` form.
- **Private repo via HTTPS + cached credentials**: `git config --global
  credential.helper store` and do one manual `git pull` to seed the
  credentials file.

If `git pull` on the VM ever prompts for a password, CI will hang/fail.

### 9.6 Health check timing (why it retries)

Right after `systemctl restart`, systemd reports the service as `active
(running)` within **milliseconds**, but gunicorn itself needs ~1–2 seconds
before it actually `listen()`s on `0.0.0.0:5000`. The first version of this
project curled the port immediately and failed with
`curl: (7) Failed to connect ... port 5000`. The current
`deploy/deploy-vcm-from-ci.sh` retries `curl -fsS -I http://127.0.0.1:5000`
once per second for **up to 30 seconds**, and only fails the pipeline if
gunicorn never answers. No action needed — just know the deploy log will
print `Health check passed ... (after Ns)` for a small `N`.

### 9.7 Triggering and watching a deploy

After the one-time setup:

```bash
git push origin main
```

Then watch **GitLab → Build → Pipelines**. The pipeline has two jobs:

- `test` — unittests in a clean Debian container. Must pass.
- `deploy_vcm` — SSHes to the VCM. Runs only if `test` passed **and** the
  required CI/CD variables are present on the branch.

A typical healthy `deploy_vcm` log ends with:

```
Started portfoliolab.service - PortfolioLab (Flask + gunicorn).
==> Health check passed on http://127.0.0.1:5000 (after 2s)
```

### 9.8 Troubleshooting cheatsheet

| Symptom in CI log | Likely cause | Fix |
|-------------------|--------------|-----|
| `Permission denied (publickey)` during SSH | Public key not on VM, or `VCM_USER`/`VCM_HOST` wrong | Re-run the `cat … >> authorized_keys` step in 9.4; test from laptop first |
| Key parsing errors, or SSH logs `identity file … type -1` | `VCM_SSH_PRIVATE_KEY_B64` not valid base64, or you pasted the **public** key | `base64 -i` the private key again; variable must decode to `-----BEGIN OPENSSH PRIVATE KEY-----` |
| `sudo: a password is required` | `sudoers.d` rule shadowed by `/etc/sudoers` — see 9.2 | Append `NOPASSWD` rules to end of `/etc/sudoers` via `visudo` |
| `git pull` prompts for credentials / hangs | VM cannot auth to GitLab non-interactively | See 9.5 |
| `curl: (7) Failed to connect to 127.0.0.1 port 5000` | gunicorn crashed on startup, or health check ran before bind | Tail `journalctl -u portfoliolab -e` on the VM; retry loop already covers slow startup |
| Job never runs even after pushing to `main` | CI/CD variables missing or branch not `main` | Rule requires `$VCM_HOST && $VCM_USER && $VCM_SSH_PRIVATE_KEY_B64` to all be set |

### 9.9 Disabling / re-enabling auto-deploy

Auto-deploy is gated entirely by the presence of the CI/CD variables — no
code change needed:

- **Pause deploys:** delete (or rename) `VCM_SSH_PRIVATE_KEY_B64` in
  GitLab CI/CD settings. `test` still runs on every push; `deploy_vcm` is
  simply skipped.
- **Rotate the deploy key:** generate a new key pair (9.4), replace
  `authorized_keys` on the VM, overwrite the GitLab variable. The next
  push uses the new key.
- **VCM auto power-off:** Duke VCM may power machines off around 6 AM.
  If deploys fail with SSH `Connection timed out`, log into
  [vcm.duke.edu](https://vcm.duke.edu) and power the VM back on.

---

## 10. Creating a dedicated admin account (for TA / grader handoff)

The app stores a role on every user (`users.role`, defaulting to `'user'`).
New accounts created via **`/register`** are always regular users. Admin
pages (`/admin/*`) and the **Admin** nav link require `role = 'admin'`.

For grading we want a **dedicated** admin login (not someone's personal
account) that the TA can use end-to-end. The safe pattern is:

1. **Register the account via the web UI** with an email you will share
   with the TA.
2. **Promote that account** to `role='admin'` by running a one-line SQL
   update on the VM (this is the only step that cannot be done from the
   browser, on purpose — no "become admin" button exists in the UI).
3. **Hand the email + password** to the TA. Do **not** reuse your own
   student account or your own password.

The repo ships a small helper, `deploy/promote-admin.sh`, that makes
step 2 safe and idempotent.

### 10.1 Step-by-step

**On your laptop, in a browser:**

- Open `http://vcm-53060.vm.duke.edu:5000/register`
- Create an account dedicated for grading, e.g.:
  - username: `ta-admin`
  - email: `ta-admin@portfoliolab.local` (any unique email works; you
    control this account so the domain does not need to be real)
  - password: a strong password you will share with the TA only

**On the VM, promote that account:**

```bash
ssh cg402@vcm-53060.vm.duke.edu
cd ~/portfoliolab
git pull                              # make sure deploy/promote-admin.sh is present
chmod +x deploy/promote-admin.sh      # first time only
./deploy/promote-admin.sh ta-admin@portfoliolab.local
```

You will see something like:

```
Found user:
  id        : 7
  username  : ta-admin
  email     : ta-admin@portfoliolab.local
  role      : user
  is_active : 1

Promote this user to 'admin'? [y/N] y
done. id=7 role is now: admin
```

**Verify in the browser:**

- Log out of any existing session.
- Log in at `/login` with the TA account.
- The top nav should now show **Admin**, and `/admin/users`,
  `/admin/transactions`, `/admin/analysis` should all return 200.

### 10.2 What the script does (and does not)

- ✅ Reads the existing user row by **exact email match** and prints it
  before changing anything.
- ✅ Is a no-op if the user is already an admin.
- ✅ Asks for `y/N` confirmation before the `UPDATE`.
- ❌ Does **not** create users, set passwords, or reset passwords —
  those go through `/register` and `/admin/users/reset-password` so
  they're subject to the app's validation and audit logging.
- ❌ Does **not** remove admin — the decision is intentional; revoke by
  running the one-liner below if ever needed.

### 10.3 Raw SQL equivalents (if the script is unavailable)

Promote:

```bash
sqlite3 ~/portfoliolab/data/portfoliolab.db \
  "UPDATE users SET role = 'admin' WHERE email = 'ta-admin@portfoliolab.local';"
```

Revoke:

```bash
sqlite3 ~/portfoliolab/data/portfoliolab.db \
  "UPDATE users SET role = 'user' WHERE email = 'ta-admin@portfoliolab.local';"
```

List all admins:

```bash
sqlite3 ~/portfoliolab/data/portfoliolab.db \
  "SELECT id, username, email, is_active FROM users WHERE role = 'admin';"
```

### 10.4 Security notes

- Never commit TA / admin passwords to git. Share them out-of-band (for
  example, via the course's private Slack / email).
- Prefer a **unique** password per grading handoff; rotate by logging in
  to the TA account and changing it, or use `/admin/users/reset-password`
  from another admin session.
- The app already logs every login attempt as a structured JSON event
  (`auth.login.success` / `auth.login.fail`) — you can confirm the TA
  actually used the account by tailing `journalctl -u portfoliolab -e`
  on the VM and grepping for the username.

---

## Files in this repo

| File | Purpose |
|------|---------|
| `wsgi.py` | Gunicorn WSGI entry |
| `deploy/bootstrap-vm.sh` | Run **on the VM**: apt, clone/pull, venv, pip, `.env` + random `SECRET_KEY` |
| `deploy/deploy-vcm-from-ci.sh` | Run **from GitLab CI over SSH** to update the VM checkout and restart the service |
| `deploy/install-ci-sudoers.sh` | Run **once on the VM** to allow non-interactive `systemctl restart/status portfoliolab` |
| `deploy/install-systemd.sh` | Run **on the VM** (with sudo): install `portfoliolab.service` |
| `deploy/promote-admin.sh` | Run **on the VM** to promote an existing user (by email) to `role='admin'`. See §10. |
| `deploy/CG402-ONE-PAGE.md` | Copy-paste flow for host **vcm-53060** + user **cg402** |
| `deploy/portfoliolab.service.cg402.example` | systemd unit for user **cg402**, **0.0.0.0:5000** |
| `deploy/portfoliolab.service.example` | Generic template (127.0.0.1:8000) |

PostgreSQL / MySQL / full PDF stack choices are **separate** from this guide; this VM setup runs the app as shipped (SQLite + gunicorn) unless you change it.
