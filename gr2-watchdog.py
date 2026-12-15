#!/usr/bin/env python3
"""Grimeage2 auto-farm watchdog. Checks all 3 bots are farming.
Silent if all good, alerts if any are idle/dead/wandering.

Uses ga_config (no hardcoded creds) and per-char safe zones from
gr2-autofarm-supervisor's CHAR_ZONE mapping. Supervises the
gr2-autofarm-supervisor.service too: if systemd shows it dead, that's an
alert (the service has Restart=always, so this only fires if systemd itself
gave up or the unit was stopped).
"""
import subprocess
import sys

sys.path.insert(0, '/home/hindsight/GA2-B')
sys.path.insert(0, '/home/hindsight/.hermes/scripts')

from ga_config import ACCOUNT_EMAIL, ACCOUNT_PASSWORD
from ga_rest import RestClient

# Per-char safe zones (mirror of gr2-autofarm-supervisor CHAR_ZONE):
# BuffBot (Lv21 sorcerer) -> zone 53 (Windmill Plains South, Lv20-22)
# HermesHeal (bishop) -> zone 53 (safe relocation 2026-08-05)
# ShieldBot (warlord) -> zone 64188 (Windy Meadow Gates, Lv21-24)
CHAR_ZONE = {1069: 53, 1070: 53, 1071: 64188}
# Safe city where the supervisor shelters rotated-out chars while they rest
# between farm slots (2026-08-05). A char idle here AF-off is NORMAL, not an
# alert — it's waiting its rotation turn.
SAFE_ZONE = 149


def _service_issue():
    """Issue string if the supervisor service is not active, else None."""
    try:
        out = subprocess.run(['systemctl', 'is-active', 'gr2-autofarm-supervisor.service'],
                             capture_output=True, text=True, timeout=15, check=False)
        if out.stdout.strip() != 'active':
            return f'⚠️ gr2-autofarm-supervisor.service is {out.stdout.strip() or "unknown"}!'
    except Exception as e:
        return f'⚠️ could not check supervisor service: {e}'
    return None


def _load_chars():
    """Login and return the normalized per-char list (exits on failure)."""
    r = RestClient(ACCOUNT_EMAIL, ACCOUNT_PASSWORD)
    r.login()
    if not getattr(r, 'token', None):
        print('[FAIL] Login failed')
        sys.exit(1)
    chars = r.get('/api/characters')
    if not isinstance(chars, list):
        print(f'[FAIL] Characters fetch failed: {chars}')
        sys.exit(1)
    per_char = []
    for c in chars:
        per_char.append({'id': c.get('id'), 'name': c.get('name'),
                         'lv': c.get('level'), 'zone': c.get('currentZoneId'),
                         'target': CHAR_ZONE.get(c.get('id')),
                         'state': c.get('state'),
                         'farming': c.get('isAutoFarming'),
                         'hp': c.get('hp') or 0, 'max_hp': c.get('maxHp') or 1})
    return per_char


def _char_issue(c):
    """Return an alert string for one char, or None when healthy."""
    name, lv = c['name'], c['lv']
    zone, target, state = c['zone'], c['target'], c['state']
    hp, max_hp = c['hp'], c['max_hp']
    sheltered = (not c['farming']) and zone == SAFE_ZONE and state != 'dead'
    if zone != target and not sheltered:
        return f'{name} (Lv{lv}): WRONG ZONE {zone} (should be {target}) | State:{state}'
    if state == 'dead' or hp <= 0:
        return f'{name} (Lv{lv}): DEAD at zone {zone}!'
    if hp < max_hp * 0.3:
        return f'{name} (Lv{lv}): LOW HP {hp}/{max_hp} at zone {zone}'
    return None

def main():
    issues = []
    svc = _service_issue()
    if svc:
        issues.append(svc)
    per_char = _load_chars()

    # The server caps 2 simultaneous farm sessions; the 3rd char is rotated
    # out to af=false (idle) by fair-rotation by design. So ONE idle char is
    # NORMAL. Only flag when the system genuinely degrades:
    #   - a char is dead / in the wrong zone (never acceptable)
    #   - MORE than one char is not-farming (>1 idle means production loss)
    #   - the farm service is down
    for c in per_char:
        issue = _char_issue(c)
        if issue:
            issues.append(issue)
    idle = [c['name'] for c in per_char if not c['farming'] and c['state'] != 'traveling']
    if len(idle) > 1:
        issues.append(f'{len(idle)} chars NOT FARMING (should be ≤1 rotated out): {" ".join(idle)}')

    if issues:
        print('⚠️  Grimeage2 Watchdog Alert:')
        for issue in issues:
            print(f'  • {issue}')
    # else: silent — all good


if __name__ == '__main__':
    main()
