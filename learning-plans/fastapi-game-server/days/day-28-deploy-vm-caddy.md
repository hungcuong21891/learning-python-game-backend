# Day 28 — Deploy to a Cloud VM with Caddy + HTTPS

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 27 — Connection Pooling, DB Tuning, Capacity Math](./day-27-pooling-capacity.md) · Next: [Day 29 — Load Test with Locust + Basic Monitoring](./day-29-load-test-monitoring.md)

**Phase:** 5 — Deploy and Validate (Phase 5 starts here)

**Measurable goal:** Stack runs on a real cloud VM (e.g., Hetzner, DigitalOcean, AWS Lightsail) reachable at a public domain over HTTPS via Caddy, serving `/health` to the public internet.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Cloud VM Choice — DO, Hetzner, Fly

A "cloud VM" is a Linux machine someone else hosts and you SSH into. For a solo game backend, the boring options beat the fancy ones:

- **Hetzner** (Germany, Finland, US): cheapest credible provider — a 2 vCPU / 4 GB / 40 GB SSD box runs ~€5/month. Great network. UI is utilitarian. Best price-to-performance for hobby and indie scale.
- **DigitalOcean**: similar specs around $12/month. Friendlier UI, lots of tutorials, marketplace one-click images. Reliable, slightly more expensive, very solo-dev-friendly.
- **Fly.io**: not a classic VM — it runs your *Docker image* in micro-VMs at edge regions, with a built-in proxy that does HTTPS for you. Different mental model: you push images, you don't SSH in. Generous free tier, great for low-latency global games. Trade-off: you give up some control and learn Fly-specific concepts.
- **AWS Lightsail / GCP Compute / Azure VMs**: same idea, more expensive at small sizes, more complex billing. Pick if your day job already lives there.

For this plan we assume a classic Linux VM (Hetzner or DO) because the skills transfer everywhere: SSH, Docker, systemd, ufw are universal. Fly is excellent but its abstractions hide exactly the pieces we want you to see once.

The one practical fact for today: 2 vCPU / 4 GB / 40 GB SSD is plenty for 500–1000 CCU of this backend; pick whichever provider has a region near your players.

*Reference: <https://www.hetzner.com/cloud>*

### SSH, Key Auth, and ufw

**SSH** (Secure Shell) is how you log into a remote Linux machine. The first hardening step on any new VM is to turn off password authentication and only accept *key pairs*. You generate a keypair on your laptop (`ssh-keygen -t ed25519`), copy the public key to the VM (`~/.ssh/authorized_keys`), and from then on the server lets you in only if you can prove ownership of the matching private key. Brute-force password attacks against `:22` are the #1 background noise on any public IP — disabling password auth removes that entire attack class.

```bash
# on your laptop
ssh-keygen -t ed25519 -C "you@laptop"
ssh-copy-id user@vm-ip      # installs your pubkey into authorized_keys

# on the VM — edit /etc/ssh/sshd_config
PasswordAuthentication no
PermitRootLogin no
# then: sudo systemctl restart ssh
```

**ufw** (Uncomplicated Firewall) is the friendly front-end to Linux's `iptables`. The default-deny posture you want: drop all inbound except SSH (22), HTTP (80), HTTPS (443). Your app listens on `:8000` *inside* Docker, but ufw blocks `:8000` from the internet — Caddy on `:443` is the only legitimate path in.

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

Plus: create a non-root sudo user (`adduser deploy`, `usermod -aG sudo deploy`) and SSH as them, never as root. Root SSH is a footgun.

The one practical fact for today: key-only SSH + ufw default-deny + non-root user is the minimum-viable VM hardening. Skip any of the three and you'll regret it.

*Reference: <https://www.digitalocean.com/community/tutorials/initial-server-setup-with-ubuntu-22-04>*

### Caddy Reverse Proxy + Auto-HTTPS

A **reverse proxy** is a server that sits in front of your app, terminates the public connection, and forwards traffic to the app on a private port. Why bother? Three reasons: (1) it gives you HTTPS without your app caring; (2) it lets one IP serve many domains/apps; (3) it absorbs concerns like compression, request limits, and graceful reload that you don't want to bake into FastAPI.

**Caddy** is a reverse proxy whose killer feature is **automatic HTTPS**: it provisions Let's Encrypt certificates for any domain you point at it on first request, renews them automatically, and redirects HTTP to HTTPS by default. Compared to nginx — where you manually wire up `certbot`, edit cert paths, and set up renewal cron — Caddy's config is one block:

```caddyfile
# /etc/caddy/Caddyfile
api.yourdomain.dev {
    reverse_proxy localhost:8000
}
```

That's the whole config. Caddy reads it, sees `api.yourdomain.dev`, asks Let's Encrypt for a cert (the ACME HTTP-01 challenge needs port 80 open — that's why ufw allowed it), serves HTTPS with auto-renewal, and proxies every request to your FastAPI on `:8000`. HTTP requests get a 301 to HTTPS for free.

Coming from nginx config files with 50 lines of TLS boilerplate, Caddy feels almost suspiciously simple. It is. The trade-off: if you need exotic TLS tricks (mTLS with custom CAs, complex rewrite rules), nginx still wins. For a solo dev shipping HTTPS in 2026, Caddy is the right default.

The one practical fact for today: a 3-line Caddyfile gives you HTTPS with auto-renewal; nothing in your FastAPI code changes.

*Reference: <https://caddyserver.com/docs/quick-starts/reverse-proxy>*

### DNS A Record

A **DNS A record** maps a domain name to an IPv4 address. When your client opens `https://api.yourdomain.dev`, its OS asks the recursive resolver "what's the IP for `api.yourdomain.dev`?" — the answer comes from your domain registrar's DNS zone, where you configured an `A` record pointing the subdomain at the VM's public IP.

```
Type: A
Name: api          (becomes api.yourdomain.dev)
Value: 203.0.113.42   (your VM's public IPv4)
TTL: 300           (5 minutes — short while you experiment)
```

Two gotchas. First, **propagation is not instant** — TTLs cache the answer at every resolver in the chain. With TTL=300 you'll usually see the change in 1–10 minutes; with the legacy TTL=86400 it can be a full day. Use `dig api.yourdomain.dev +short` or `nslookup` to confirm what the world sees. Second, **Caddy's auto-HTTPS depends on DNS being correct first**: if `api.yourdomain.dev` doesn't resolve to the VM, Let's Encrypt can't validate ownership and cert issuance fails. Order: DNS first, then start Caddy.

If you also want IPv6 reachability, add a separate `AAAA` record with the VM's IPv6 address. Optional but cheap.

The one practical fact for today: set the A record before starting Caddy, use TTL=300 while experimenting, and verify with `dig` before debugging anything else.

*Reference: <https://www.cloudflare.com/learning/dns/dns-records/dns-a-record/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run cloud-VM deploys with Caddy in real game backends — not a second teaching pass on the theory above.

- **Key-only SSH, non-root user, ufw default-deny — non-negotiable on minute one of every new VM.** A fresh public IP starts seeing brute-force `:22` traffic within hours. The trio above removes the entire "password guessing" attack class; skipping any of the three is how a `htop` shows an unexpected `xmrig` process the next morning.
- **Caddy owns HTTPS — FastAPI never sees TLS, never reads a cert path.** The reverse proxy terminates TLS, talks plaintext to `localhost:8000` over the loopback. App stays portable (it doesn't care whether it's behind Caddy, nginx, or Fly's proxy), and cert rotation is Caddy's problem, not yours.
- **DNS A record FIRST, Caddy start SECOND — order matters because Let's Encrypt validates ownership via HTTP-01.** If the subdomain doesn't resolve to the VM, ACME fails and Caddy logs it as a cert error you'll spend an hour decoding. `dig api.yourdomain.dev +short` before `systemctl start caddy`, every time.
- **Port `:8000` is firewalled OFF from the public internet. Only `:22`, `:80`, `:443` are open.** A "harmless" exposed app port is how someone bypasses the rate limiter, the CORS policy, and the security headers all at once. The proxy is the only path in; defence in depth means even an attacker on the VM's LAN can't talk to FastAPI directly.
- **`restart: unless-stopped` on every compose service, and verify with an actual reboot.** "The stack survives a reboot" is the cheapest disaster-recovery test there is. If `docker compose up` doesn't bring the app + DB + Redis + Caddy back automatically, you don't have a deploy, you have a tutorial.

## Exercises

### 1. Reproduce — Provision and deploy
- **Task:** Spin up a small VM (2 vCPU / 2 GB is enough for this stage). Set up SSH-only login (disable password). Install Docker + docker compose plugin. `git clone` your repo, set production `.env`, `docker compose up -d`. Open firewall ports 80 and 443.
- **Definition of Done:** `curl http://<vm-ip>:8000/health` from your laptop returns 200.
- **Acceptance Criteria:**
  - [ ] SSH password auth disabled (`PasswordAuthentication no` in `sshd_config`).
  - [ ] Only ports 22, 80, 443 open to the world; 8000 NOT open externally.
  - [ ] App auto-starts on VM reboot (`restart: unless-stopped` works).

### 2. Reapply — Caddy + HTTPS
- **Task:** Point a subdomain (e.g., `api.yourdomain.dev`) at the VM. Install Caddy on the host (or as a compose service) with a Caddyfile that reverse-proxies `api.yourdomain.dev` to `localhost:8000`. Verify `https://api.yourdomain.dev/health` returns 200 with a valid cert.
- **Definition of Done:** Browser shows the padlock; `curl -v` shows TLS 1.3 and a Let's Encrypt cert.
- **Acceptance Criteria:**
  - [ ] Cert auto-renews (Caddy handles this; document where renewal logs live).
  - [ ] HTTP redirects to HTTPS automatically.
  - [ ] Direct access to `:8000` from the public internet is blocked at the firewall.

## Self-Check

- Reboot the VM. Does the stack come back, including HTTPS, with no manual steps?
