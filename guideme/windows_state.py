"""Independent UIA state proofs for a bounded subset of Explorer and Settings."""

from contextlib import ExitStack

from guideme.contracts import ControlRole, SemanticTarget, WindowState
from guideme.windows_scope import ScopeLost, Surface
from guideme.windows_uia import Ambiguous, CURRENT_ENABLED, Discovery, TARGET_ROLES, automation


SURFACE_STATES = {
    Surface.EXPLORER: (WindowState.EXPLORER_THIS_PC, WindowState.EXPLORER_LOCAL_DOCUMENTS,
                       WindowState.EXPLORER_FIXTURE_SIBLING),
    Surface.SETTINGS: (WindowState.SETTINGS_HOME, WindowState.SETTINGS_SYSTEM,
                       WindowState.SETTINGS_ACCESSIBILITY, WindowState.SETTINGS_TEXT_SIZE,
                       WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY),
}

_SIBLING = "GuideMe-Sibling-RecoveryFixture"
_SIBLING_MARKER = "GuideMe-Sibling-Marker-RecoveryFixture.txt"


def _named(view, stack, parent, name, roles, *, selected=False):
    node = view.sole(view.shown(view.matches(stack, parent, ((30005, name),), roles, selected=selected)))
    if node:
        view.require_ancestry(stack, node)
    return node


def _explorer(view, stack):
    bar = view.sole(view.shown(view.matches(stack, view.root, ((30011, "PART_BreadcrumbBar"),))))
    if bar:
        crumbs = view.shown(view.matches(stack, bar, roles=(ControlRole.SPLIT_BUTTON,)))
        if len(crumbs) == 3 and all(view.uia.named(node, name)
                                   for node, name in zip(crumbs, ("This PC", "Documents", _SIBLING))):
            for node in crumbs:
                view.require_ancestry(stack, node)
            return _explorer_sibling(view, stack, crumbs)
        if len(crumbs) != 1:
            return None
        location, = crumbs
        view.require_ancestry(stack, location)
        at_pc = view.uia.named(location, "This PC")
        at_documents = view.uia.named(location, "Documents")
    else:
        roles = (ControlRole.TOOL_BAR,)
        pc = _named(view, stack, view.root, "Address: This PC", roles)
        documents = _named(view, stack, view.root, "Address: This PC > Documents", roles)
        sibling = _named(view, stack, view.root, f"Address: This PC > Documents > {_SIBLING}", roles)
        if sum(bool(node) for node in (pc, documents, sibling)) > 1:
            raise Ambiguous
        if sibling:
            return _explorer_sibling(view, stack, (sibling,))
        location, at_pc, at_documents = pc or documents, bool(pc), bool(documents)
    if not (at_pc or at_documents):
        return None

    # The local navigation node must agree with the address. A bare Documents
    # breadcrumb or a selected Documents node under another provider is insufficient.
    local = view.local_documents(stack)
    selected = view.shown(view.matches(stack, view.root, ((30005, "Documents"),),
                                       (ControlRole.TREE_ITEM,), selected=True))
    if at_pc and not selected:
        return WindowState.EXPLORER_THIS_PC, (location,)
    if at_documents and view.uia.same(local, view.sole(selected)):
        view.require_ancestry(stack, local)
        return WindowState.EXPLORER_LOCAL_DOCUMENTS, (location, local)
    return None


def _explorer_sibling(view, stack, address):
    local = view.local_documents(stack)
    selected = _named(view, stack, view.root, "Documents", (ControlRole.TREE_ITEM,), selected=True)
    if not local or not selected or not view.uia.same(local, selected):
        return None
    items = view.sole(view.shown(view.matches(stack, view.root, ((30011, "ItemsView"),), (ControlRole.LIST,))))
    if not items:
        return None
    view.require_ancestry(stack, items)
    marker = _named(view, stack, items, _SIBLING_MARKER, (ControlRole.LIST_ITEM, ControlRole.DATA_ITEM))
    this_pc = _named(view, stack, view.root, "This PC", (ControlRole.TREE_ITEM,))
    if marker and this_pc and view.flag(this_pc, CURRENT_ENABLED) and view.same_parent(stack, this_pc, local):
        return WindowState.EXPLORER_FIXTURE_SIBLING, (*address, local, items, marker, this_pc)
    return None


def _settings(view, stack):
    nav_roles = TARGET_ROLES[SemanticTarget.ACCESSIBILITY]
    page_roles = TARGET_ROLES[SemanticTarget.TEXT_SIZE]
    home, system, accessibility = (
        _named(view, stack, view.root, name, nav_roles, selected=True)
        for name in ("Home", "System", "Accessibility")
    )
    if sum(bool(node) for node in (home, system, accessibility)) > 1:
        raise Ambiguous
    overview = _named(view, stack, view.root, "Visual effects", page_roles)
    heading = _named(view, stack, view.root, "Text size", (ControlRole.TEXT,))
    slider = _named(view, stack, view.root, "Text size", (ControlRole.SLIDER,))
    if accessibility and not overview and heading and slider:
        return WindowState.SETTINGS_TEXT_SIZE, (accessibility, heading, slider)
    if accessibility and overview and not (heading or slider):
        return WindowState.SETTINGS_ACCESSIBILITY, (accessibility, overview)
    if overview or heading or slider:
        return None  # unknown or transitional page
    if home:
        return WindowState.SETTINGS_HOME, (home,)
    if system:
        display = _named(view, stack, view.root, "Display", page_roles)
        if display:
            nav = _named(view, stack, view.root, "Accessibility", nav_roles)
            if nav and view.flag(nav, CURRENT_ENABLED) and view.same_parent(stack, system, nav):
                return WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY, (system, display, nav)
            return WindowState.SETTINGS_SYSTEM, (system, display)
    return None


def read_window_state(scope, guard):
    """Return a stable enum. Match two current reads against the same scoped root."""
    scan = _explorer if scope.surface is Surface.EXPLORER else _settings
    with automation(guard) as uia, ExitStack() as stack:
        first = Discovery(uia, stack, scope)
        first.require_safe()
        previous = scan(first, stack)
        second = Discovery(uia, stack, scope)
        second.require_safe()
        current = scan(second, stack)
        if not uia.same(first.root, second.root):
            raise ScopeLost
        if previous is None or current is None:
            return None
        old_state, old_nodes = previous
        state, nodes = current
        if old_state is not state or not all(uia.same(a, b) for a, b in zip(old_nodes, nodes, strict=True)):
            raise ScopeLost
        return state
