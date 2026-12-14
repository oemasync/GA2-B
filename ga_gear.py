"""Module ga_gear — extracted from grimeage_agent.py (behavior-preserving split)."""
from ga_catalog import ARMOR_TREE, WEAPON_TREE


def get_armor_tree(character_class=None, pdef=0):
    """Determine if char should use wizard, fighter, or tank armor tree.

    NOTE: the pre-fix signature was ``(character_class, pdef=dataclass,
    has_shield=None)`` with a dead ``None or`` in the condition, so
    ``pdef > 80`` was the only live test (and the default was a class
    object that would TypeError if compared). The unused ``has_shield``
    parameter was dropped; the sole in-repo caller passed it positionally
    with no effect.
    """
    if character_class == 'wizard':
        return ARMOR_TREE['wizard']
    if pdef and pdef > 80:
        return ARMOR_TREE['tank']
    return ARMOR_TREE['fighter']


def _current_weapon(current_gear):
    for gear in (current_gear or []):
        if gear.get('slot') in ('main_hand', 'off_hand'):
            return (gear.get('itemName', ''),
                    gear.get('pAtk', 0) or 0,
                    gear.get('mAtk', 0) or 0)
    return None, 0, 0


def _current_body(current_gear):
    for gear in (current_gear or []):
        if gear.get('slot') == 'body':
            return gear.get('itemName', ''), gear.get('pDef', 0) or 0
    return None, 0


def suggest_gear_upgrade(character_class=None, current_gear=None, gold=None):
    """Suggest next gear upgrades based on current equipment and gold."""
    gold = gold or 0
    suggestions = []

    weapon_tree = WEAPON_TREE.get(character_class, WEAPON_TREE.get('fighter', []))
    cur_name, cur_p_atk, cur_m_atk = _current_weapon(current_gear)
    for name, _, p_atk, m_atk, _, cost in weapon_tree:
        if cur_name != name and gold >= cost and (p_atk > cur_p_atk or m_atk > cur_m_atk):
            suggestions.append({'type': 'weapon', 'name': name, 'cost': cost,
                                'pAtk': p_atk, 'mAtk': m_atk})

    armor_tree = get_armor_tree(character_class, 0)
    cur_body, cur_body_pdef = _current_body(current_gear)
    for name, slot, p_def, m_def, _, cost in armor_tree:
        if slot == 'body' and cur_body != name and gold >= cost and p_def > cur_body_pdef:
            suggestions.append({'type': 'armor', 'name': name, 'slot': slot,
                                'cost': cost, 'pDef': p_def})

    suggestions.sort(key=lambda x: x.get('cost', 999999))
    return suggestions
