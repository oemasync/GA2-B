"""Module ga_gear — extracted from grimeage_agent.py (behavior-preserving split)."""
__all__ = ['get_armor_tree', 'suggest_gear_upgrade']
from ga_catalog import ARMOR_TREE, WEAPON_TREE


def get_armor_tree(character_class=None, pdef=0):
    '''Determine if char should use wizard, fighter, or tank armor tree.'''
    if character_class == 'wizard':
        return ARMOR_TREE['wizard']
    if pdef > 80:
        return ARMOR_TREE['tank']
    return ARMOR_TREE['fighter']


def _equipped_by_slot(current_gear, slots):
    for gear in (current_gear or []):
        if gear.get('slot') in slots:
            return gear
    return None


def _weapon_suggestions(character_class, current_gear, gold):
    weapon_tree = WEAPON_TREE.get(character_class, WEAPON_TREE.get('fighter', []))
    weapon = _equipped_by_slot(current_gear, ('main_hand', 'off_hand')) or {}
    current_weapon_name = weapon.get('itemName', '') if weapon else None
    current_p_atk = weapon.get('pAtk', 0) or 0
    current_m_atk = weapon.get('mAtk', 0) or 0
    out = []
    for name, _, p_atk, m_atk, _, cost in weapon_tree:
        if current_weapon_name != name and (gold or 0) >= cost and (p_atk > current_p_atk or m_atk > current_m_atk):
            out.append({'type': 'weapon', 'name': name, 'cost': cost, 'pAtk': p_atk, 'mAtk': m_atk})
    return out


def _armor_suggestions(character_class, current_gear, gold):
    armor_tree = get_armor_tree(character_class, 0)
    body = _equipped_by_slot(current_gear, ('body',)) or {}
    current_body = body.get('itemName', '') if body else None
    current_body_pdef = body.get('pDef', 0) or 0
    out = []
    for name, slot, p_def, m_def, _, cost in armor_tree:
        if slot == 'body' and current_body != name and (gold or 0) >= cost and p_def > current_body_pdef:
            out.append({'type': 'armor', 'name': name, 'slot': slot, 'cost': cost, 'pDef': p_def})
    return out


def suggest_gear_upgrade(character_class=None, current_gear=None, gold=None, has_shield=False):
    '''Suggest next gear upgrades based on current equipment and gold.

    has_shield is retained for caller compatibility; armor-tree selection
    currently keys off class/pdef only (see get_armor_tree).'''
    suggestions = (
        _weapon_suggestions(character_class, current_gear, gold)
        + _armor_suggestions(character_class, current_gear, gold))
    suggestions.sort(key=lambda x: x.get('cost', 999999))
    return suggestions


