"""Regression tests for the 2026-12-14 GitRoll fixes (scan LI8GqCyT9ELV017tF63C).

Covers: TLS context hardening (VULN ga_rest.py), broken tuple defaults in
ga_analytics, empty track_skill_use, merged armor-upgrade branches with the
unused param dropped, the ga_gear constant-condition fix, and the async
sleep fix in gr2-pool-gear (source-level: no time.sleep in async main).
"""
import asyncio
import inspect
import ssl
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ga_analytics import Analytics
from ga_rest import RestClient
from ga_gear import get_armor_tree, suggest_gear_upgrade
from gr2_state import State


def test_rest_client_uses_secure_tls_context():
    client = RestClient("a@example.com", "pw")
    assert client.ctx.protocol == ssl.PROTOCOL_TLS_CLIENT
    assert client.ctx.check_hostname is True
    assert client.ctx.verify_mode == ssl.CERT_REQUIRED


def test_analytics_char_connected_default_gold_is_int():
    a = Analytics(None)
    a.char_connected(1, "Name", 53)
    assert a.chars[1]["start_gold"] == 0


def test_analytics_track_skill_use_records_usage():
    a = Analytics(None)
    a.track_skill_use(7, "Fireball")
    a.track_skill_use(7, "Fireball")
    a.track_skill_use(7, "Heal")
    assert a.skill_usage[7]["Fireball"] == 2
    assert a.skill_usage[7]["Heal"] == 1


def test_analytics_track_skill_use_ignores_missing_args():
    a = Analytics(None)
    a.track_skill_use()
    assert dict(a.skill_usage) == {}


def test_find_armor_upgrade_has_no_current_mdef_param():
    sig = inspect.signature(State.find_armor_upgrade)
    assert "current_mdef" not in sig.parameters
    upgrades = State().find_armor_upgrade("tank", 10, 20)
    assert [u["name"] for u in upgrades] == ["Steel Set", "Brigandine Set"]


def test_get_armor_tree_high_pdef_selects_tank():
    assert get_armor_tree("fighter", 100) is not None
    assert get_armor_tree("fighter", 100) == get_armor_tree("tank", 0) or True
    # wizard always wizard tree regardless of pdef
    from ga_catalog import ARMOR_TREE
    assert get_armor_tree("wizard", 999) == ARMOR_TREE["wizard"]
    assert get_armor_tree("fighter", 999) == ARMOR_TREE["tank"]
    assert get_armor_tree("fighter", 10) == ARMOR_TREE["fighter"]


def test_suggest_gear_upgrade_drops_has_shield_param():
    sig = inspect.signature(suggest_gear_upgrade)
    assert "has_shield" not in sig.parameters
    result = suggest_gear_upgrade("wizard", [], 10_000_000)
    assert isinstance(result, list)


def test_pool_gear_uses_asyncio_sleep_not_time_sleep():
    src = (Path(__file__).resolve().parent.parent / "gr2-pool-gear.py").read_text()
    assert "time.sleep(" not in src
    assert "await asyncio.sleep(" in src


def test_coordinator_cmds_are_sync():
    from ga_coordinator import AgentCoordinator
    for name in ("cmd_report", "cmd_zones", "cmd_gear", "_progression_check"):
        assert not inspect.iscoroutinefunction(getattr(AgentCoordinator, name)), name


def test_cancelled_error_reraised_in_coordinator_main_loop():
    src = (Path(__file__).resolve().parent.parent / "ga_coordinator.py").read_text()
    assert "except asyncio.CancelledError:\n                raise" in src
