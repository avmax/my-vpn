# Install & use manual

Run commands from the repo root on this Mac. Why things are this way: [architecture.md](architecture.md).

1. [Control Mac (once)](#1-control-mac-once)
2. [Exit server](#2-exit-server)
3. [MacBook](#3-macbook)
4. [iPhone](#4-iphone)
5. [Keenetic router](#5-keenetic-router)
6. [Daily use](#6-daily-use)
7. [Troubleshooting](#7-troubleshooting)

---

## 1. Control Mac (once)

```bash
python3 -m venv .venv && .venv/bin/pip install ansible pyyaml cryptography "qrcode[pil]" anthropic
.venv/bin/python scripts/init-secrets.py          # secrets/secrets.yml; back it up
cp inventory/hosts.example.yml inventory/hosts.yml
```

---

## 2. Exit server

### Existing exits and new rentals

| Provider | Result |
|---|---|
| Hostung (`hostung-de`) | Current router exit, replacement endpoint `213.209.135.1:443`. Old `.6` was still the outbound address in the Dec 15 test |
| Timeweb Almaty (`timeweb-almaty`) | Shared host; Dec 19 SSH/subscription checks timed out. Do not select as a fallback without a fresh tunnel test |
| Xorek (`xorek-de`) | Shared host; service active through Hostung on Dec 19, but last direct home tunnel test failed |
| Dicloud, Uzbekistan | Discussed for a one-day test; not yet present in the inventory. Keep any new server unpublished (`ready: false`) until tested |

Earlier provider measurements are dated in [tests/RESULTS.md](tests/RESULTS.md). Reachability, prices and payment
conditions can change; test the offered IP from both home and mobile networks before committing to a rental.

### New server: steps

1. **Rent:** Ubuntu 24.04, 1 vCPU / 1 GB for a small personal VPN. Choose daily billing for a one-day test if offered.
2. **Check from home before anything else:**
   ```bash
   tests/reach.sh <ip>
   ```
   An SSH banner confirms SSH reachability. Curl `rc=7` on an unused 443 port is a connection failure, not proof
   that a future TLS tunnel will work; `28` is a timeout, not proof of filtering. ICMP may be disabled.
   After installation, test the actual VPN listener and application traffic from each intended network.
3. **Add your SSH key.** You type the root password from the provider's email:
   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<ip>
   ```
4. **DNS:** GoDaddy → avmax.me → DNS → add record **A**, name `vpn<name>`, value `<ip>`, TTL 600.
5. **Inventory** (`inventory/hosts.yml`, under `eu_candidates`):
   ```yaml
           new-server:
             ansible_host: <ip>
             vpn_domain: vpn<name>.avmax.me
             ready: false
   ```
6. **Install** (firewall, SSH hardening, website + certificate, Xray on 443, AmneziaWG):
   ```bash
   cd ansible && ../.venv/bin/python -m ansible.cli.playbook site.yml -l new-server && cd ..
   ```
   If a brand-new server fails with `Could not get lock /var/lib/dpkg`, Ubuntu's first-boot updates are running. Wait 15 minutes and run it again.
7. **Test from home:**
   ```bash
   .venv/bin/python clients/gen.py
   tests/router-tunnel.sh new-server       # exit country, Instagram/YouTube/Claude, 100 MB speed
   UT=0 tests/availability.sh new-server   # services as the server sees them
   ```
   Check the exit IP, sustained transfers and actual YouTube/Telegram use. Compare speed with the purchased
   international bandwidth: a 10 Mbit/s test VPS cannot pass a 50 Mbit/s threshold. Geolocation and traceroute
   are diagnostic clues, not guarantees. An HTTP challenge from a site needs a browser check, not an automatic pass.
   Test the iPhone separately on mobile data and home Wi-Fi; a Mac test does not establish phone compatibility.
8. **Give it to devices:** delete `ready: false`, run `clients/gen.py`, and publish (next section). Then pick it in Shadowrocket.
9. **Give it to the router:** see [5.6](#56-switch-the-routers-exit-server).

### Publish subscriptions (vpn.avmax.me)

Devices pull their server list and rules from `https://vpn.avmax.me/s/<token>/…`. The exact URLs are in
`clients/out/SUBSCRIPTION-URLS.txt` (per-device server lists). For the rules URL, replace the final device name
in one of those URLs with `avmax-split.conf`; `clients/out/shadowrocket-import-url.txt` contains its import deep link.
DNS `vpn` points to Almaty (`92.118.115.34`). On Dec 19 the host was
unreachable over SSH and subscription HTTPS; recover access before publishing or requesting a refresh.

```bash
.venv/bin/python clients/gen.py
cd ansible && ../.venv/bin/python -m ansible.cli.playbook sub-shared.yml -l timeweb-almaty && cd ..
```

Run this after any change to servers or rules. Back up the current files first, then verify every deployed
subscription and rules file matches the generated version. Devices pick it up on their next successful refresh.

### Shared hosts (Almaty and Xorek): Xray only

```bash
cd ansible && ../.venv/bin/python -m ansible.cli.playbook xray-only.yml -l timeweb-almaty && cd ..
```

Keep shared hosts in group `no_deploy`, with port 8443 and Reality target `kolesa.kz`. Their existing web servers and firewalls stay untouched.
For Xorek, use the same command with `-l xorek-de`. Xorek has unrelated application services on ports 80/443;
inspect the current layout before deployment and never run `site.yml` there.

To remove VPN and subscription hosting from **Almaty** completely (and move the `vpn` DNS record to wherever subscriptions go next):

```bash
ssh root@92.118.115.34 'systemctl disable --now xray xray-geo-update.timer; rm -rf /usr/local/bin/xray /usr/local/etc/xray /usr/local/share/xray /etc/systemd/system/xray*; ufw delete allow 8443/tcp'
ssh root@92.118.115.34 'sed -i "/import \/etc\/caddy\/avmax-vpn.caddy/d" /etc/caddy/Caddyfile && rm -rf /etc/caddy/avmax-vpn.caddy /var/www/avmax-vpn && systemctl reload caddy'
```

### Moscow node (later, for travelling)

Put a cheap Moscow VPS under `msk` in the inventory, then:

```bash
cd ansible && ../.venv/bin/python -m ansible.cli.playbook site.yml -l msk && ../.venv/bin/python -m ansible.cli.playbook site.yml -l eu -e msk_link_enabled=true && cd ..
.venv/bin/python clients/gen.py
```

---

## 3. MacBook

1. Install **Shadowrocket** from the Mac App Store (non-Russian Apple ID).
2. **Servers:** with Shadowrocket open, run:
   ```bash
   u=$(awk '/^mac:/ {print $2}' clients/out/SUBSCRIPTION-URLS.txt)
   open "shadowrocket://add/sub://$(printf %s "$u" | base64 | tr '+/' '-_' | tr -d '=\n')?remark=avmax"
   ```
   Group **avmax** appears. (Manual way: **+ → Type: Subscribe → URL**. The **Import…** button won't take links.)
3. **Rules:** take the Mac subscription URL in `SUBSCRIPTION-URLS.txt` and replace its final `mac` path segment
   with `avmax-split.conf`. **Config** tab → **+** → paste that HTTPS URL → **Use Config**.
   Then on **Home**, set **Global Routing → Config**.
4. **Settings → Proxy → Proxy Type: None (TUN Mode).** With **HTTP**, Shadowrocket also sets the system proxy
   127.0.0.1:1082; apps that copied it (Claude) stop working once Shadowrocket is off. Restart such apps after the change.
5. Turn off any other VPN. Select **avmax-hostung-de** (the selected server is the default) and turn the switch on.
6. **Settings → Permissions → Location:** allow. Without it the Wi-Fi name is invisible and the home rule never fires.
7. **Settings → On Demand:** **Always On** off, **On Demand** on. Rules, in this order (**+**):
   - **Disconnect**, Network **Wi-Fi**, SSIDs `Keenetic-0650` (at home the router does the VPN)
   - **Connect**, Network **Any**
8. **System Settings → Wi-Fi → Details…** (Keenetic-0650) → **Private Wi-Fi address: Fixed**. The router's policy
   recognises the Mac by this address.
9. Router: put the Mac in policy `xkeen` (5.5).
10. **Check:** `tests/leak-check.sh`. The foreign view should show the exit; ip.beget.ru should show your home address.

To swap the rules file, switch to **default.conf** first. Shadowrocket won't delete the config in use.

---

## 4. iPhone

The same steps work for a family member's iPhone; it then shares your login.

1. Install **Shadowrocket** from the App Store. With a Russian Apple ID: App Store → profile → **Sign Out** (App Store only,
   not iCloud), sign in with the non-Russian ID, install, sign back.
2. On the Mac, open the two QR codes and scan each with the iPhone's **Camera** app → tap the yellow **Shadowrocket** link.
   (Shadowrocket's own scanner ignores these codes.)
   ```bash
   open clients/out/iphone/shadowrocket-1-subscribe.png clients/out/iphone/shadowrocket-2-rules.png
   ```
   The codes contain your login. Close them afterwards and don't share them.
3. **Config → avmax-split.conf → Use Config**, then **Home → Global Routing → Config**.
4. Tap **avmax-hostung-de** (the default) and turn the switch on.
5. **Settings → Permissions → Location:** allow.
6. **Settings → On Demand:** **Always On** off, **On Demand** on, rules **Disconnect · Wi-Fi · `Keenetic-0650`**, then
   **Connect · Any**.
7. iOS **Settings → Wi-Fi → (i)** (Keenetic-0650) → **Private Wi-Fi Address: Fixed**.
8. Router: put the iPhone in policy `xkeen` (5.5).
9. **Check:** on mobile data ipinfo.io shows the exit. On home Wi-Fi Shadowrocket shows *Not Connected* and ipinfo.io still
   shows the exit (via the router).

**Server subscription:** the routing config does not add servers. If no subscription group is visible on the iPhone,
open `clients/out/iphone/shadowrocket-1-subscribe.png` on the Mac and scan it with the iPhone Camera,
then follow the Shadowrocket import prompt. This imports the server subscription separately from the routing config.
For an existing subscription, tap the circular-arrow refresh button on the **avmax** group (visible in the
user's screenshots). Other versions may expose refresh in the subscription details; do not assume a swipe gesture.

Scanning an individual `reality-<server>.png` adds a **local server**, not an entry managed by the avmax subscription.
Hostung's `avmax-hostung-de` and `avmax-hostung-de-xhttp` entries are two transports to one server, not two VPSs.

**After adding a server:** also refresh `avmax-split.conf` under **Config**, then select **Use Config** and keep
**Global Routing → Config**. The refreshed file includes the new server IP in the direct rules. If the app cannot
refresh the file, import the newly generated `clients/out/sub/avmax-split.conf` instead. VLESS credentials stay
in the server subscription, but the rules file contains a private subscription-token URL in `update-url`.
Treat the rules file as private too.

---

## 5. Keenetic router

Keenetic Giga KN-1012, KeeneticOS 5.1.6, admin at `http://192.168.1.1`. Devices in policy `xkeen` get the VPN with no app:
Russian sites go direct, the rest via the exit.

### 5.1 Web admin

1. **System → Components:** add **OPKG** and **Kernel modules for Netfilter**. The router reboots.
2. **Internet → DNS:** enable DNS-over-HTTPS (dns.google, cloudflare-dns.com).
3. **System → Access:** move the web admin off port 443.
4. **Internet → ISP connection:** IPv6 off.
5. **Network accelerator off.** It takes over long UDP streams and skips XKeen, so call audio dies every few minutes:
   ```bash
   ssh root@192.168.1.1 'ndmc -c "no ppe software"; ndmc -c "no ppe hardware"; ndmc -c "system configuration save"'
   ```

### 5.2 USB stick (Entware)

On this Mac. It erases the stick and refuses anything that isn't an external USB disk:

```bash
HOMEBREW_NO_AUTO_UPDATE=1 brew install e2fsprogs
router/make-usb.sh            # lists disks, e.g. disk4
router/make-usb.sh disk4
```

Plug it into the router → **Applications → OPKG → Drive: OPKG → Save**. Wait until **Diagnostics → System log** says
Entware is installed.

### 5.3 SSH key

In your own Terminal (you type the passwords):

1. `ssh root@192.168.1.1`, password `keenetic`, answer `yes`.
2. `passwd` sets a new root password. Keep it in your password manager.
3. Add this Mac's key. It goes in `/opt/etc/dropbear/`, not `~/.ssh/`:
   ```sh
   echo '<line from ~/.ssh/id_ed25519.pub>' >> /opt/etc/dropbear/authorized_keys && chmod 600 /opt/etc/dropbear/authorized_keys
   ```
4. `exit`, then check: `ssh -o BatchMode=yes root@192.168.1.1 true` should succeed with no password prompt.
5. Keep SSH's PID file in RAM. Otherwise a stale file left on the stick can stop SSH from starting after a reboot:
   ```bash
   ssh root@192.168.1.1 'sed -i "s#^PIDFILE=.*#PIDFILE=\"/var/run/dropbear.pid\"#" /opt/etc/config/dropbear.conf'
   ```

### 5.4 XKeen and our files

Install it in a real terminal, because the setup asks questions:

```bash
ssh -t root@192.168.1.1 'opkg update && opkg install curl tar && sh -c "$(curl -fsSL https://raw.githubusercontent.com/jameszeroX/XKeen/main/install.sh)" x -s'
```

Answers: core **1** (Xray) → release **9** → `v26.7.28` → GeoSite **0** → GeoIP **0** → exclude Russian IPs **1** →
auto-update **1**, 05:00 → start on boot **1**.

Copy our files. The router has no SFTP, so `scp` needs `-O`:

```bash
.venv/bin/python clients/gen.py
R=root@192.168.1.1; X=clients/out/keenetic/xkeen
scp -O $X/04_outbounds.json $X/05_routing.json $R:/opt/etc/xray/configs/
ssh $R mkdir -p /opt/etc/xray/routing && scp -O $X/routing/*.json $R:/opt/etc/xray/routing/     # never into configs/
scp -O $X/ip_exclude.lst $R:/opt/etc/xkeen/
ssh $R mkdir -p /opt/etc/xray/servers && scp -O $X/servers/*.json $R:/opt/etc/xray/servers/            # for vpn-mode server
scp -O router/vpn-mode.sh $R:/opt/bin/vpn-mode
ssh $R 'chmod +x /opt/bin/vpn-mode && vpn-mode geo && XRAY_LOCATION_ASSET=/opt/etc/xray/dat xray run -test -confdir /opt/etc/xray/configs && vpn-mode on'
```

### 5.5 Choose which devices get the VPN

XKeen only proxies members of the connection policy `xkeen`:

1. **Internet → Connection priorities → Add policy** `xkeen`, and tick **Провайдер 1** in it.
2. **Policy bindings:** drag devices from **Default policy** onto `xkeen`.
3. Whole home: make `xkeen` the default policy of the **Home** segment.

The current setup uses **per-device assignments**, not a whole-home default. On a new Mac/iPhone, set its
private Wi-Fi address to **Fixed** for `Keenetic-0650`, identify its current IP/MAC in the router, register it,
and assign `xkeen`. A saved device with the same name but another MAC may be an old entry.

`my-vpn status` being on does **not** prove that this device is assigned or that the selected server is reachable.
With local VPN apps disconnected, open `https://2ip.io/` or `https://1.1.1.1/cdn-cgi/trace` on the device itself.
Compare the IP with the server's observed outbound IP. Russian sites may intentionally see the home ISP IP.
The Dec 15 MacBook Pro issue was fixed by assigning its actual Wi-Fi MAC, and the user confirmed recovery.

### 5.6 Switch the router's exit server

```bash
my-vpn servers                 # numbered list; current server marked
my-vpn switch                  # choose by number; Enter or q cancels
my-vpn switch hostung-de        # or choose by name
```

Install `my-vpn` on the control Mac using the [README instructions](README.md#router-vpn-onoff-switch-server).
Switching preserves on/off state; choosing the current server does not restart it.

The list holds every exit in the inventory except `ready: false` ones. For a profile/rule update, first record
`my-vpn status` and back up `/opt/etc/xray` and `/opt/etc/xkeen/ip_exclude.lst` privately. Refresh the stored files:

```bash
.venv/bin/python clients/gen.py
R=root@192.168.1.1; X=clients/out/keenetic/xkeen
ssh $R 'mkdir -p /opt/etc/xray/servers /opt/etc/xray/routing'
scp -O $X/servers/*.json $R:/opt/etc/xray/servers/
scp -O $X/routing/*.json $R:/opt/etc/xray/routing/
scp -O $X/ip_exclude.lst $R:/opt/etc/xkeen/
```

Apply the **previously selected** server and routing mode. For the current Hostung/Reality setup:

```bash
ssh root@192.168.1.1 vpn-mode server hostung-de
ssh root@192.168.1.1 vpn-mode via reality
my-vpn status
```

Use the underlying `vpn-mode server` command here: `my-vpn switch` intentionally skips a server already selected.
This refreshes the active outbound after an IP change. Both commands keep the previous on/off state; a running
VPN briefly restarts. Validate the combined config with `xray run -test` as in 5.4 and test a policy-assigned client.
XKeen's firewall/ipset refresh may finish after the restart command returns; allow it to settle and verify the
new server address is in `user_exclude` with `ipset test user_exclude <ip>` on the router.
If a server was retired, remove only its named stored profile after selecting a working replacement.
New exits' IPs must reach the router's direct list, or devices running Shadowrocket at home get tunnelled twice.

### 5.7 VPN on/off

```bash
my-vpn off       # everything direct
my-vpn on        # assigned devices: Russian direct, the rest via VPN
my-vpn status
```

- **Without a terminal:** `http://192.168.1.1` → **Internet → Connection priorities → Policy bindings**, then move the devices
  from `xkeen` back to **Default policy**.
- **Last resort:** unplug the USB stick.
- **One tap:** make a Shortcuts app shortcut with **Run Script Over SSH** (host `192.168.1.1`, port `22`, user `root`,
  script `vpn-mode off`), and a second one for `on`.
- **One device always direct:** leave it in **Default policy** (5.5).

### 5.8 Fallback if Reality gets blocked

This only works with our own exit, which runs AmneziaWG (Almaty doesn't).

1. **Internet → Other connections → WireGuard → Load from file:** `clients/out/keenetic/awg-<server>.conf`.
2. Create policy `awg-fallback` containing only that tunnel. Assign no devices to it.
3. Run `ssh root@192.168.1.1 xkeen -pbr codes`. Put the code for `awg-fallback` into `ansible/group_vars/all/main.yml` as
   `xkeen_awg_mark`, run `gen.py`, and copy `04_outbounds.json` again.
4. `ssh root@192.168.1.1 vpn-mode via awg`. To go back: `vpn-mode via reality`.

---

## 6. Daily use

**Send a site direct or via VPN.** Edit `rules/custom.json`:

```json
{ "direct": ["example-bank.com", "203.0.113.0/24"], "proxy": ["some-site.ru"], "block": [] }
```

`example.com` covers it and all subdomains. `full:api.example.com` is one exact host, and `geosite:yandex` is a whole category.
Then run `gen.py`, publish subscriptions (section 2), and update the router files (5.6).

**Find all of a company's domains:**

```bash
.venv/bin/python rules/expand.py yandex.ru                  # preview
.venv/bin/python rules/expand.py yandex.ru --ai             # also ask Claude (needs an Anthropic API key)
.venv/bin/python rules/expand.py yandex.ru --apply direct   # write to custom.json
```

**Switch server on Mac or iPhone:** tap another server in the **avmax** group.

**VPN off on Mac or iPhone:** turn **On Demand** off first, then the switch. Otherwise it reconnects.

**Abroad:** select `avmax-<server>-abroad`. This needs the Moscow node.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| Home internet is broken | `my-vpn off` for direct access, or `my-vpn switch` to an exit with a fresh successful test (5.6) |
| One Mac shows the ISP IP despite VPN on | Match its current Wi-Fi MAC/IP, register it and assign `xkeen` (5.5); test with local VPN apps off |
| In calls, others stop hearing you every ~5 min | The router's accelerator is back on. Turn it off (5.1, step 5) |
| An app stops after a VPN change | Check the selected server, DNS and stale system-proxy settings; reconnect and compare another app before switching protocols |
| Shadowrocket says connected, but nothing loads | Check server reachability and refresh servers/rules when the subscription host is available. Reconnect and compare Wi-Fi/mobile data. Keep the tested Xray pin, but do not assume every failure is a version mismatch |
| Instagram fails now and then | The exit routes through Russia (Almaty). Use `hostung-de` |
| New server: `tcp 443 rc=28` in `reach.sh` | Timeout: check the service/listener/firewall and compare networks. A replacement IP can help; Hostung's .1 replacement worked where .6 failed |
| `ssh root@192.168.1.1`: "Connection refused" | SSH didn't start. Unplug the router's USB stick, plug it back in, wait 1 min. Then do 5.3 step 5 |
| `scp` to the router fails | Add `-O` |
| Shadowrocket Import: "not in the correct format" | Use a Subscribe URL, a QR code, or `open "vless://…"` |
| `curl https://www.gosuslugi.ru` fails | It refuses curl. Check in a browser |
