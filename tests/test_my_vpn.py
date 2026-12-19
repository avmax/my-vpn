"""Exercise the local CLI; fake only SSH to avoid changing the home VPN."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'my-vpn'


class MyVpnTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.state = self.root / 'state'
        self.state.write_text('hostung-de')
        ssh = self.root / 'ssh'
        ssh.write_text('''#!/bin/bash
case "${*: -1}" in
  'vpn-mode servers')
    [ "${FAIL_LIST:-0}" = 0 ] || exit 255
    for s in hostung-de timeweb-almaty; do
      if [ "$s" = "$(cat "$STATE")" ]; then echo "* $s"; else echo "  $s"; fi
    done ;;
  'vpn-mode status')
    if [ "${FAIL_RESTART:-0}" = 1 ] && [ "$(cat "$STATE")" = timeweb-almaty ]; then VPN_STATE=off; fi
    echo "vpn: ${VPN_STATE:-on}, server: $(cat "$STATE"), outbound: reality" ;;
  'vpn-mode server timeweb-almaty')
    [ "${FAIL_SWITCH:-0}" = 0 ] || exit 1
    echo timeweb-almaty > "$STATE"
    echo 'server: timeweb-almaty' ;;
  'vpn-mode on') echo 'vpn: on (foreign via VPN, Russian direct)' ;;
  *) echo 'Unexpected router operation' >&2; exit 99 ;;
esac
''')
        ssh.chmod(0o755)
        self.env = dict(os.environ, PATH=str(self.root) + ':' + os.environ['PATH'], STATE=str(self.state))

    def run_cli(self, *args, stdin='', **env):
        return subprocess.run(['/bin/bash', str(SCRIPT), *args], input=stdin,
                              text=True, capture_output=True, env=dict(self.env, **env))

    def test_number_selects_server_and_reports_verified_status(self):
        r = self.run_cli('switch', stdin='2\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('1) hostung-de', r.stdout)
        self.assertIn('2) timeweb-almaty', r.stdout)
        self.assertEqual(self.state.read_text().strip(), 'timeweb-almaty')
        self.assertIn('vpn: on, server: timeweb-almaty', r.stdout)

    def test_invalid_choice_reprompts_without_switching(self):
        r = self.run_cli('switch', stdin='999999999999999999999999\nabc\n\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.state.read_text(), 'hostung-de')
        self.assertIn('Cancelled', r.stdout)

    def test_eof_cancels(self):
        r = self.run_cli('switch')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.state.read_text(), 'hostung-de')

    def test_direct_switch_validates_name(self):
        r = self.run_cli('switch', 'timeweb-almaty')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.state.read_text().strip(), 'timeweb-almaty')
        r = self.run_cli('switch', 'hostung-de; touch unwanted')
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.state.read_text().strip(), 'timeweb-almaty')

    def test_current_server_does_not_restart(self):
        r = self.run_cli('switch', stdin='1\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.state.read_text(), 'hostung-de')

    def test_failed_list_or_switch_is_not_reported_as_success(self):
        for env in ({'FAIL_LIST': '1'}, {'FAIL_SWITCH': '1'}):
            with self.subTest(env=env):
                r = self.run_cli('switch', stdin='2\n', **env)
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(self.state.read_text(), 'hostung-de')
                self.assertNotIn('vpn: on, server: timeweb-almaty', r.stdout)

    def test_switch_preserves_off_state(self):
        r = self.run_cli('switch', stdin='2\n', VPN_STATE='off')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('vpn: off, server: timeweb-almaty', r.stdout)

    def test_on_detects_router_that_did_not_start(self):
        r = self.run_cli('on', VPN_STATE='off')
        self.assertNotEqual(r.returncode, 0)

    def test_switch_reports_failed_restart(self):
        r = self.run_cli('switch', stdin='2\n', FAIL_RESTART='1')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('vpn: off', r.stdout)

    def test_default_shows_status(self):
        r = self.run_cli()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('vpn: on, server: hostung-de', r.stdout)


if __name__ == '__main__':
    unittest.main()
