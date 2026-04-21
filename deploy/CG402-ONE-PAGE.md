# One-page: your VM `vcm-53060` + NetID `cg402`

I cannot log into your Duke VM for you. Do this **on your Mac**, then **on the VM**.

## A. From your Mac — copy the scripts up (after `git push` includes `deploy/*.sh`)

Replace the path below if your local clone lives elsewhere.

```bash
scp /path/to/portfoliolab/deploy/bootstrap-vm.sh cg402@vcm-53060.vm.duke.edu:~/
scp /path/to/portfoliolab/deploy/install-systemd.sh cg402@vcm-53060.vm.duke.edu:~/
scp /path/to/portfoliolab/deploy/install-ci-sudoers.sh cg402@vcm-53060.vm.duke.edu:~/
```

Or: SSH in and `nano bootstrap-vm.sh` / paste file contents.

## B. SSH

```bash
ssh cg402@vcm-53060.vm.duke.edu
chmod +x ~/bootstrap-vm.sh ~/install-systemd.sh ~/install-ci-sudoers.sh
```

## C. On the VM — install app (pick **your** Git URL + branch)

Example (change if your fork/branch differs):

```bash
~/bootstrap-vm.sh 'https://gitlab.oit.duke.edu/zz417/big-bucks.git' 'mrs177/v2-live-trade'
```

If the branch is `main`:

```bash
~/bootstrap-vm.sh 'https://gitlab.oit.duke.edu/YOUR_GROUP/YOUR_REPO.git' 'main'
```

## D. Optional: Alpha Vantage

```bash
nano ~/portfoliolab/.env
```

## E. Quick run (manual test, Ctrl+C to stop)

```bash
cd ~/portfoliolab && source .venv/bin/activate
gunicorn --bind 0.0.0.0:5000 --workers 2 run:app
```

Browser: **http://vcm-53060.vm.duke.edu:5000/**

## F. systemd (auto-start after reboot)

```bash
~/install-systemd.sh
```

Reboot check: `sudo reboot`, log back in, `sudo systemctl status portfoliolab`.

## G. Automatic deploy from GitLab CI (optional but rubric-friendly)

```bash
~/install-ci-sudoers.sh
# Then confirm the rule is actually effective — NOT shadowed by /etc/sudoers:
sudo -l -U cg402
sudo -k && sudo -n /usr/bin/systemctl status portfoliolab --no-pager
```

If the second command still asks for a password, `/etc/sudoers` probably
contains a trailing `cg402 ALL=(ALL) ALL` line that overrides
`/etc/sudoers.d/portfoliolab-ci`. Fix: `sudo visudo` and append the
three `NOPASSWD` lines from `deploy/install-ci-sudoers.sh` to the very
end of `/etc/sudoers`. See `deploy/VCM.md` section 9.2.

Then in **GitLab → Settings → CI/CD → Variables**, add:

- `VCM_HOST=vcm-53060.vm.duke.edu`
- `VCM_USER=cg402`
- `VCM_SSH_PRIVATE_KEY_B64=<base64 of a password-less ed25519 private key>`
  (on macOS: `base64 -i ~/.ssh/vcm_gitlab_ci | pbcopy`)

Mark `VCM_SSH_PRIVATE_KEY_B64` as **Masked + Protected**. The repo's
`.gitlab-ci.yml` will then auto-deploy pushes to `main`. See
`deploy/VCM.md` §9 for the full walkthrough and troubleshooting.

Remember: VCM may **auto power-off at 6:00 AM** — turn VM on in the web UI before demos.
