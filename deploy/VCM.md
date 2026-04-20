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

This repo includes a deploy job in **`.gitlab-ci.yml`** plus the remote helper
script **`deploy/deploy-vcm-from-ci.sh`**. Once the one-time setup below is
done, every push to **`main`** will:

1. run the unittest suite,
2. SSH to the VCM,
3. `git pull --ff-only` the configured branch,
4. reinstall Python deps, and
5. restart `portfoliolab`.

### One-time VM setup

Run these on the VM after the app already works manually:

```bash
cd ~/portfoliolab
chmod +x deploy/install-ci-sudoers.sh
./deploy/install-ci-sudoers.sh
```

That installs a very small sudoers rule so CI can run:

- `systemctl restart portfoliolab`
- `systemctl status portfoliolab`

without prompting for a password.

### One-time GitLab CI/CD variables

In **GitLab → Settings → CI/CD → Variables**, add:

| Variable | Value |
|----------|-------|
| `VCM_HOST` | `vcm-53060.vm.duke.edu` |
| `VCM_USER` | `cg402` |
| `VCM_SSH_PRIVATE_KEY` | private key for a deploy SSH key that can log into the VM |
| `VCM_APP_DIR` | `/home/cg402/portfoliolab` (optional; default already matches this repo) |
| `VCM_DEPLOY_BRANCH` | `main` (optional; default is `main`) |

Recommended: mark the private key variable as **masked** and **protected**.

### SSH key notes

Create a dedicated deploy key pair on your laptop:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/vcm_gitlab_ci -C "gitlab-ci-vcm"
```

Append the **public** key to the VM:

```bash
cat ~/.ssh/vcm_gitlab_ci.pub | ssh cg402@vcm-53060.vm.duke.edu \
  'mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys'
```

Then paste the **private** key into GitLab variable `VCM_SSH_PRIVATE_KEY`.

If the VM clone uses a private GitLab remote, make sure the VM itself can still
run `git pull` non-interactively (for example via HTTPS with cached creds or a
separate deploy key). For the public course repo URL, no extra Git auth is
needed on the VM.

---

## Files in this repo

| File | Purpose |
|------|---------|
| `wsgi.py` | Gunicorn WSGI entry |
| `deploy/bootstrap-vm.sh` | Run **on the VM**: apt, clone/pull, venv, pip, `.env` + random `SECRET_KEY` |
| `deploy/deploy-vcm-from-ci.sh` | Run **from GitLab CI over SSH** to update the VM checkout and restart the service |
| `deploy/install-ci-sudoers.sh` | Run **once on the VM** to allow non-interactive `systemctl restart/status portfoliolab` |
| `deploy/install-systemd.sh` | Run **on the VM** (with sudo): install `portfoliolab.service` |
| `deploy/CG402-ONE-PAGE.md` | Copy-paste flow for host **vcm-53060** + user **cg402** |
| `deploy/portfoliolab.service.cg402.example` | systemd unit for user **cg402**, **0.0.0.0:5000** |
| `deploy/portfoliolab.service.example` | Generic template (127.0.0.1:8000) |

PostgreSQL / MySQL / full PDF stack choices are **separate** from this guide; this VM setup runs the app as shipped (SQLite + gunicorn) unless you change it.
