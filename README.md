# avmax personal VPN

Russian sites go direct, everything else goes through our server abroad over VLESS + Reality, which looks like ordinary HTTPS to DPI.
At home the Keenetic router covers devices assigned to its `xkeen` connection policy. Joining the Wi-Fi alone does not enable VPN.
Away from home, the MacBook and iPhone use Shadowrocket.

- [user-manual.md](user-manual.md): install and daily use
- [architecture.md](architecture.md): how it works and why
- [tests/RESULTS.md](tests/RESULTS.md): measurements

## Status (2026-12-19)

| Part | State |
|---|---|
| Hostung | `hostung-de` 213.209.135.1:443; selected on the router. Xray 26.7.28 and Caddy are active. Dec 19 router-path checks: exit .6 (Sweden), YouTube 204, Telegram web 200. User confirmed iPhone recovery after refresh/reconnect on Nov 28. DNS `vpnhostung.avmax.me` still points at .6; final provider/DNS cutover is not complete |
| Almaty | `timeweb-almaty` 92.118.115.34:8443. Dec 19: SSH times out both from home and through Hostung. Not a verified working fallback |
| Xorek | `xorek-de` 64.188.119.205:8443, shared host. Xray 26.7.28 is active when checked through Hostung. Last direct home tunnel test (Nov 28) timed out; current end-to-end availability is not established |
| Subscriptions | `vpn.avmax.me` still resolves to Almaty. Dec 19: HTTPS fetches time out. Generated files contain three servers / four entries (Hostung Reality and XHTTP); publication must be verified before asking devices to refresh |
| Router | VPN on, `hostung-de`, Reality. Only policy `xkeen` / `Policy0` members use it. MacBook Pro .109 was assigned Dec 15 and the user confirmed it works; binding remains present |
| Uzbekistan | Dicloud one-day VPS discussed; no provisioned Uzbekistan server is recorded in this inventory |
| Moscow node (travel) | not built |

Once the subscription origin is reachable and publication has been verified, refresh both the **avmax server subscription**
and **avmax-split.conf** in Shadowrocket to pick up the Hostung address change.
The subscription's existing Hostung entries now use `213.209.135.1`; the config adds that address to direct rules
and keeps the old address during the transition. Xorek's direct rule is also included. Credentials are unchanged.

## Router: VPN on/off, switch server

On the Mac, use `my-vpn` from any directory:

```bash
my-vpn                  # status: VPN on/off and selected server
my-vpn on               # Russian sites direct, everything else via VPN
my-vpn off              # everything direct
my-vpn servers          # numbered server list, current server marked
my-vpn switch           # choose a server by number; Enter or q cancels
my-vpn switch hostung-de     # or select a tested server by name
my-vpn help
```

`switch` reads the options from the router and preserves its on/off state.
Choosing the current server does not restart it. Selecting a different server
briefly restarts the running VPN; switching while it is off only selects the
server for the next `my-vpn on`. Status confirms the selected configuration,
not whether that server is reachable from your ISP or whether a particular device belongs to the VPN policy.

The command uses your existing SSH key to reach `root@192.168.1.1`; connect to
your home network first. Install on another Mac from the repository root:

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/scripts/my-vpn" "$HOME/.local/bin/my-vpn"
```

Ensure `~/.local/bin` is on your shell's PATH. The script stays in the repo,
so keep the checkout at the same path. The underlying commands still work,
e.g. `ssh root@192.168.1.1 vpn-mode status`.
On a new control Mac, first install its SSH public key on the router and verify the router's SSH host key
with one interactive connection; `my-vpn` deliberately rejects unknown host keys and password prompts.

If one device shows the home ISP address on `2ip.io`, identify its **current** Wi-Fi MAC/IP in the router,
register it, and assign it to `xkeen` ([manual 5.5](user-manual.md#55-choose-which-devices-get-the-vpn)).
Keep its private Wi-Fi address **Fixed** for this network. Test from that device with its local VPN off;
router-originated requests are direct and do not test a LAN device's tunnel.

Without a terminal: `http://192.168.1.1` → **Internet → Connection priorities → Policy bindings**, then move the devices
from `xkeen` back to **Default policy**. Last resort: unplug the router's USB stick.

## Commands

```bash
.venv/bin/python clients/gen.py                                    # regenerate all client files after any change
cd ansible && ../.venv/bin/python -m ansible.cli.playbook sub-shared.yml -l timeweb-almaty && cd ..   # publish subscriptions
cd ansible && ../.venv/bin/python -m ansible.cli.playbook site.yml -l <dedicated-server> && cd ..    # dedicated exit only
tests/reach.sh <ip>                     # new server: reachable from the home line? (before installing)
tests/router-tunnel.sh <server>         # tunnel from the home line: exit country, sites, speed
UT=0 tests/availability.sh <server>     # services as seen from the server
tests/leak-check.sh                     # what Russian and foreign sites see from this Mac
```

## Layout

```
ansible/     site.yml (own exit), xray-only.yml + sub-shared.yml (shared host), group_vars/all/main.yml
inventory/   hosts.yml (gitignored; see hosts.example.yml)
secrets/     secrets.yml (gitignored; back it up)
clients/     gen.py → clients/out/ (gitignored): subscriptions, QR codes, rules, router files
rules/       custom.json (your overrides), expand.py (one domain → all its domains)
router/      vpn-mode.sh (on/off switch on the router), make-usb.sh (Entware stick), keenetic-policy.sh
tests/       reach, router-tunnel, availability, leak-check, matrix/remote (test Mac), RESULTS.md
```

## Don't break

- **Almaty and Xorek are shared hosts with unrelated application services.** Do not assume their application layout is unchanged.
  Use only `xray-only.yml` for their VPN service. Publish subscriptions with `sub-shared.yml -l timeweb-almaty`.
  Group `no_deploy` keeps `site.yml` off both hosts. After editing the inventory, run `ansible-playbook site.yml --list-hosts`.
- **Xray stays at the tested 26.7.28 pin.** A prior 26.9.8 compatibility failure was observed with Shadowrocket 2.2.92;
  do not infer that every connection failure has this cause. Verify upgrades on the actual Mac/iPhone before changing the pin.
- **Server links, QR codes, rules-file update URLs and `secrets/` grant access.** Keep them private.

## Release and production publishing

The default GitHub branch is **`main`** (`git@github.com:avmax/my-vpn.git`); this repo has no `master` or automatic deployment pipeline.
Pushing Git publishes source and instructions. Production subscriptions and router files are deployed separately.

1. Run `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v`, shell syntax checks and `git diff --check`.
2. Regenerate clients, review the server names/endpoints and direct rules without exposing credentials, and keep a private backup.
3. Check Ansible syntax and target lists from `ansible/`; shared hosts must remain excluded from `site.yml`.
4. Publish subscriptions with `sub-shared.yml -l timeweb-almaty` only when that host is reachable. Fetch every published file
   and compare it with `clients/out/sub/`; a successful Git push does not prove publication.
5. Update router profiles, routing variants and exclusions using [manual 5.6](user-manual.md#56-switch-the-routers-exit-server),
   preserving its selected server and on/off state. Test from a policy-assigned LAN device.
6. Commit only source/docs/tests, then push `main`. Never stage local inventory, `.env`, secrets or generated client files.

If a production host is unreachable, report that deployment as blocked rather than marking it successful.
