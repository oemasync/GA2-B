#!/usr/bin/env python3
"""One-time gold-pool + gear-up pass for GA2-B (2026-08-05, remote-only).

Goal: get BuffBot (sorcerer, Lv21) funded + a proper staff so he stops dying.
All operations (warehouse deposit/withdraw, shop buy, inventory equip) work
REMOTELY from hunting zones — no city travel, no 2-WS slot contention, no
travel-timeout abort paths (the June-era city-travel dance caused the exit-1
failures). Flow:
  1. ShieldBot (richest) deposits most of his gold to the ACCOUNT-SHARED
     warehouse (NPC 1051 — NOT characterId).
  2. BuffBot withdraws, buys Arcane Staff (itemId 87) + Steel armor set,
     equips everything.
Run with supervisor STOPPED (no slot contention)."""
import asyncio
import sys
import time

sys.path.insert(0, '/home/hindsight/GA2-B')
sys.path.insert(0, '/home/hindsight/.hermes/scripts')

from ga_config import ACCOUNT_EMAIL, ACCOUNT_PASSWORD
from ga_rest import RestClient
from grimeage_agent import CHARACTERS

ZONES = {1069: 53, 1070: 64188, 1071: 64188}

def log(m):
    print(f'[{time.strftime("%H:%M:%S")}] {m}', flush=True)

async def _pool_snapshot(r):
    for cid in ZONES:
        c = r.get(f'/api/characters/{cid}')
        log(f'{CHARACTERS[cid]["name"]}: gold={c.get("gold")} hp={c.get("hp")} zone={c.get("currentZoneId")}')


async def _pool_deposit(r):
    # 1. ShieldBot (richest) deposits most of his gold to the shared pool.
    c = r.get('/api/characters/1071')
    sb_gold = c.get('gold') or 0
    deposit = max(0, sb_gold - 15000)  # keep 15k for himself
    res = r.post('/api/warehouse/1051/deposit-gold', {'characterId': 1071, 'amount': deposit})
    log(f'ShieldBot deposit {deposit}: {res}')
    await asyncio.sleep(1)


async def _pool_withdraw(r):
    # 2. BuffBot withdraws from the pool.
    wg = r.get('/api/warehouse/1051/gold')
    log(f'Warehouse balance: {wg}')
    need = 360000
    res = r.post('/api/warehouse/1051/withdraw-gold', {'characterId': 1069, 'amount': need})
    log(f'BuffBot withdraw {need}: {res}')
    await asyncio.sleep(1)
    c = r.get('/api/characters/1069')
    log(f'BuffBot gold after withdraw: {c.get("gold")}')


async def _pool_buy_gear(r):
    # 3. Buy Arcane Staff (itemId 87) — m_atk 55 (remote buy, works from zone)
    res = r.post('/api/shop/8/buy', {'characterId': 1069, 'itemId': 87, 'quantity': 1})
    log(f'Buy Arcane Staff: {res}')
    await asyncio.sleep(1)
    # Buy Steel armor pieces: Plate 96, Greaves 98, Helm 95, Gauntlets 97, Boots 99
    for item_id, nm in [(96, 'Steel Plate'), (98, 'Steel Greaves'), (95, 'Steel Helm'),
                        (97, 'Steel Gauntlets'), (99, 'Steel Boots')]:
        res = r.post('/api/shop/8/buy', {'characterId': 1069, 'itemId': item_id, 'quantity': 1})
        log(f'Buy {nm}: {res}')
        await asyncio.sleep(0.5)


def _pool_equip_map(bag):
    equip_map = {}
    for b in bag:
        nm = b.get('itemName')
        if nm == 'Arcane Staff':
            equip_map['main_hand'] = b.get('id')
        elif nm == 'Steel Plate':
            equip_map['body'] = b.get('id')
        elif nm == 'Steel Greaves':
            equip_map['legs'] = b.get('id')
        elif nm == 'Steel Helm':
            equip_map['head'] = b.get('id')
        elif nm == 'Steel Gauntlets':
            equip_map['gloves'] = b.get('id')
        elif nm == 'Steel Boots':
            equip_map['boots'] = b.get('id')
    return equip_map


async def _pool_equip_gear(r):
    # 4. Equip the staff + best armor via inventory equip
    inv = r.get('/api/inventory/1069')
    bag = inv.get('bag') or []
    for slot, inv_id in _pool_equip_map(bag).items():
        res = r.post('/api/inventory/1069/equip', {'inventoryId': inv_id})
        log(f'Equip {slot}: {res}')
        await asyncio.sleep(0.5)
    c = r.get('/api/characters/1069')
    log(f'BuffBot after gear: gold={c.get("gold")} hp={c.get("hp")}/{c.get("maxHp")}')


def _pool_verify_staff(r):
    # 5. Re-verify equipped main hand is the staff (m_atk class check)
    inv = r.get('/api/inventory/1069')
    for e in (inv.get('equipped') or []):
        if e.get('itemType') == 'weapon':
            log(f'BuffBot main weapon: {e.get("itemName")} {e.get("statsJson")}')


async def main():
    r = RestClient(ACCOUNT_EMAIL, ACCOUNT_PASSWORD)
    r.login()
    if not getattr(r, 'token', None):
        log('LOGIN FAILED')
        return 1

    # Snapshot starting gold
    await _pool_snapshot(r)

    # REMOTE-ONLY flow (verified 2026-08-05): the warehouse is ACCOUNT-SHARED
    # and deposit/withdraw/buy ALL work from hunting zones — no city travel,
    # no 2-WS slot contention, no travel-timeout abort paths. The June-era
    # city-travel dance was the source of the exit-1 failures (travel aborts).
    await _pool_deposit(r)
    await _pool_withdraw(r)
    await _pool_buy_gear(r)
    await _pool_equip_gear(r)
    _pool_verify_staff(r)

    # Final state
    await _pool_snapshot(r)
    return 0

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
