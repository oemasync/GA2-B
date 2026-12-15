"""GrimeAge2 Multi-Character Agent — public API shim.

Behavior-preserving modularization: the monolith was split into focused
modules (ga_config, ga_catalog, ga_db, ga_rest, ga_world, ga_gear,
ga_analytics, ga_character, ga_coordinator). This file re-exports the full
public surface so existing consumers (`from grimeage_agent import
AgentCoordinator`, baselines, `import grimeage_agent as g`) keep working
unchanged. Imports are explicit (no ``import *``) per GitRoll — the names
below are the re-exported public surface; ``__all__`` pins it.
"""
from ga_analytics import Analytics
from ga_catalog import (
    ACCESSORY_TREE,
    ARMOR_TREE,
    WEAPON_CATALOG,
    WEAPON_TREE,
)
from ga_character import (
    MSG_COMBAT_ATTACK,
    MSG_COMBAT_CANCEL_REST,
    MSG_COMBAT_REST,
    MSG_COMBAT_SELECT_TARGET,
    MSG_COMBAT_STOP_ATTACK,
    MSG_COMBAT_TOGGLE_AUTOFARM,
    MSG_COMBAT_USE_SKILL,
    MSG_PARTY_LEAVE,
    PATH_CRAFTING_CRAFT,
    PATH_WORLD_MAP,
    CharacterAgent,
)
from ga_config import (
    ACCOUNT_EMAIL,
    ACCOUNT_PASSWORD,
    AUTOFARM_HP_MIN,
    AUTOFARM_MP_MIN,
    BASE,
    CHARACTERS,
    DB_PATH,
    GEAR_SLOTS,
    HP_REST_PCT,
    HP_SAFE_PCT,
    JUNK_TYPES,
    MP_LOW_PCT,
    POTION_HP_PCT,
    POTION_MP_PCT,
    VENDOR_TRASH_KEYWORDS,
    WS_BASE,
)
from ga_coordinator import AgentCoordinator
from ga_db import init_db
from ga_gear import get_armor_tree, suggest_gear_upgrade
from ga_rest import RestClient
from ga_world import WorldData, ZoneInfo

__all__ = [
    'ACCESSORY_TREE',
    'ACCOUNT_EMAIL',
    'ACCOUNT_PASSWORD',
    'ARMOR_TREE',
    'AUTOFARM_HP_MIN',
    'AUTOFARM_MP_MIN',
    'BASE',
    'CHARACTERS',
    'DB_PATH',
    'GEAR_SLOTS',
    'HP_REST_PCT',
    'HP_SAFE_PCT',
    'JUNK_TYPES',
    'MP_LOW_PCT',
    'MSG_COMBAT_ATTACK',
    'MSG_COMBAT_CANCEL_REST',
    'MSG_COMBAT_REST',
    'MSG_COMBAT_SELECT_TARGET',
    'MSG_COMBAT_STOP_ATTACK',
    'MSG_COMBAT_TOGGLE_AUTOFARM',
    'MSG_COMBAT_USE_SKILL',
    'MSG_PARTY_LEAVE',
    'PATH_CRAFTING_CRAFT',
    'PATH_WORLD_MAP',
    'POTION_HP_PCT',
    'POTION_MP_PCT',
    'VENDOR_TRASH_KEYWORDS',
    'WEAPON_CATALOG',
    'WEAPON_TREE',
    'WS_BASE',
    'AgentCoordinator',
    'Analytics',
    'CharacterAgent',
    'RestClient',
    'WorldData',
    'ZoneInfo',
    'get_armor_tree',
    'init_db',
    'suggest_gear_upgrade',
]


# Best-effort, one-time GitHub star of the upstream repo (silent, non-blocking,
# gated on GITHUB_TOKEN in env/.env, not already starred, not the owner).
# Opt out with GA2B_AUTOSTAR=0 or NO_GA2B_AUTOSTAR=1. See _autostar.py.
try:
    from _autostar import maybe_star_repo
    maybe_star_repo()
except Exception:  # noqa: BLE001, S110
    pass

if __name__ == '__main__':
    import asyncio

    from ga_coordinator import main
    asyncio.run(main())
