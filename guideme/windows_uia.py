"""Scoped, read-only subset of the Windows UI Automation COM client."""

import ctypes as c
from contextlib import ExitStack, contextmanager
from ctypes import wintypes as w
from uuid import UUID

from guideme.contracts import ControlRole, SemanticCandidate, SemanticTarget
from guideme.windows_scope import ScopeLost, Surface, api


TARGET_ROLES = {
    SemanticTarget.LOCAL_DOCUMENTS: (ControlRole.TREE_ITEM,),
    SemanticTarget.ACCESSIBILITY: (ControlRole.LIST_ITEM, ControlRole.TREE_ITEM, ControlRole.TAB_ITEM),
    SemanticTarget.TEXT_SIZE: (ControlRole.BUTTON, ControlRole.LIST_ITEM, ControlRole.HYPERLINK),
}
SURFACE_TARGETS = {
    Surface.EXPLORER: (SemanticTarget.LOCAL_DOCUMENTS,),
    Surface.SETTINGS: (SemanticTarget.ACCESSIBILITY, SemanticTarget.TEXT_SIZE),
}


class Ambiguous(Exception):
    """More than one element meets a scoped semantic query."""


class VariantValue(c.Union):
    _fields_ = [("integer", c.c_int32), ("boolean", c.c_short), ("string", c.c_void_p),
                ("record", c.c_void_p * 2)]


class Variant(c.Structure):
    _fields_ = [("kind", c.c_ushort), ("reserved", c.c_ushort * 3), ("value", VariantValue)]


# IUIAutomation and IUIAutomationElement use the Windows SDK COM ABI. These are
# vtable slots including IUnknown. The worker never requests action patterns.
COMPARE_ELEMENTS, ELEMENT_FROM_HANDLE, CONTROL_WALKER = 3, 6, 14
CONTROL_CONDITION, PROPERTY_CONDITION, AND_ARRAY, OR_ARRAY = 18, 23, 27, 30
FIND_FIRST, FIND_ALL = 5, 6
CURRENT_PID, CURRENT_ROLE, CURRENT_NAME = 20, 21, 23
CURRENT_ENABLED, CURRENT_PASSWORD, CURRENT_HWND, CURRENT_OFFSCREEN, CURRENT_BOUNDS = 28, 35, 36, 38, 43
GET_PARENT, ARRAY_LENGTH, ARRAY_ELEMENT = 3, 3, 4
DESCENDANTS = 4


def method(ptr, index, result, *arguments):
    if not ptr:
        raise ScopeLost
    table = c.cast(ptr, c.POINTER(c.POINTER(c.c_void_p)))[0]
    return c.WINFUNCTYPE(result, c.c_void_p, *arguments)(table[index])


def release(ptr):
    method(ptr, 2, w.ULONG)(ptr)


def check_hresult(result):
    if result < 0:
        raise ScopeLost


@contextmanager
def automation(guard):
    ole32 = c.WinDLL("ole32")
    oleaut = c.WinDLL("oleaut32")
    initialize = api(ole32, "CoInitializeEx", w.LONG, c.c_void_p, w.DWORD)
    create = api(ole32, "CoCreateInstance", w.LONG, c.c_void_p, c.c_void_p, w.DWORD,
                 c.c_void_p, c.POINTER(c.c_void_p))
    guard()
    check_hresult(initialize(None, 0))  # COINIT_MULTITHREADED
    try:
        with ExitStack() as stack:
            clsid = UUID("ff48dba4-60ef-4201-aa87-54103eef594e").bytes_le
            iid = UUID("30cbe57d-d9d0-452a-ab13-7ac5ac4825ee").bytes_le
            ptr = c.c_void_p()
            guard()
            check_hresult(create(clsid, None, 1, iid, c.byref(ptr)))  # CLSCTX_INPROC_SERVER
            if not ptr:
                raise ScopeLost
            stack.callback(release, ptr)
            yield Automation(ptr, oleaut, guard)
    finally:
        ole32.CoUninitialize()


class Automation:
    def __init__(self, ptr, oleaut, guard):
        self.ptr = ptr
        self.guard = guard
        self.alloc = api(oleaut, "SysAllocString", c.c_void_p, w.LPCWSTR)
        self.free = api(oleaut, "SysFreeString", None, c.c_void_p)
        self.length = api(oleaut, "SysStringLen", w.UINT, c.c_void_p)

    def out(self, ptr, slot, kind, *arguments, manage=None):
        self.guard()
        types = tuple(type(arg) for arg in arguments)
        value = kind()
        call = method(ptr, slot, w.LONG, *types, c.POINTER(kind))
        check_hresult(call(ptr, *arguments, c.byref(value)))
        if manage is not None and value:
            manage(value)
        self.guard()
        return value

    def object(self, stack, ptr, slot, *arguments):
        return self.out(ptr, slot, c.c_void_p, *arguments, manage=lambda value: stack.callback(release, value))

    def property(self, stack, identifier, value):
        variant = Variant()
        if type(value) is str:
            bstr = self.alloc(value)
            if not bstr:
                raise ScopeLost
            stack.callback(self.free, bstr)
            variant.kind, variant.value.string = 8, bstr  # VT_BSTR
        elif type(value) is bool:
            variant.kind, variant.value.boolean = 11, -int(value)  # VT_BOOL
        else:
            variant.kind, variant.value.integer = 3, value  # VT_I4
        return self.object(stack, self.ptr, PROPERTY_CONDITION, c.c_int(identifier), variant)

    def combine(self, stack, slot, conditions):
        array = (c.c_void_p * len(conditions))(*(entry.value for entry in conditions))
        return self.object(stack, self.ptr, slot, c.cast(array, c.POINTER(c.c_void_p)), c.c_int(len(array)))

    def same(self, left, right):
        return bool(left and right and self.out(self.ptr, COMPARE_ELEMENTS, w.BOOL, left, right).value)

    def named(self, element, expected):
        with ExitStack() as stack:
            value = self.out(element, CURRENT_NAME, c.c_void_p,
                             manage=lambda bstr: stack.callback(self.free, bstr))
            return bool(value and self.length(value) == len(expected)
                        and c.wstring_at(value, len(expected)) == expected)


class Discovery:
    def __init__(self, uia, stack, scope):
        self.uia = uia
        self.subject = scope.subject
        self.root = uia.object(stack, uia.ptr, ELEMENT_FROM_HANDLE, c.c_void_p(scope.subject.hwnd))
        if self.integer(self.root, CURRENT_PID) != self.subject.pid:
            raise ScopeLost
        if uia.out(self.root, CURRENT_HWND, c.c_void_p).value != self.subject.hwnd:
            raise ScopeLost
        self.walker = uia.object(stack, uia.ptr, CONTROL_WALKER)
        self.control = uia.object(stack, uia.ptr, CONTROL_CONDITION)
        self.process = uia.property(stack, 30002, self.subject.pid)  # UIA_ProcessIdPropertyId

    def integer(self, node, slot):
        return self.uia.out(node, slot, c.c_int).value

    def flag(self, node, slot):
        return bool(self.uia.out(node, slot, w.BOOL).value)

    def require_safe(self):
        # Check only a password flag. Values and other text properties are never read.
        with ExitStack() as stack:
            password = self.uia.property(stack, 30019, True)  # UIA_IsPasswordPropertyId
            condition = self.uia.combine(stack, AND_ARRAY, (self.process, password))
            if (self.flag(self.root, CURRENT_PASSWORD)
                    or self.uia.object(stack, self.root, FIND_FIRST, c.c_int(DESCENDANTS), condition)):
                raise ScopeLost

    def matches(self, stack, root, properties=(), roles=(), *, selected=False):
        uia = self.uia
        conditions = [self.control, self.process]
        for group in (properties, tuple((30003, role) for role in roles)):
            options = tuple(uia.property(stack, identifier, value) for identifier, value in group)
            if options:
                conditions.append(uia.combine(stack, OR_ARRAY, options) if len(options) > 1 else options[0])
        if selected:
            conditions.append(uia.property(stack, 30079, True))  # UIA_SelectionItemIsSelectedPropertyId
        condition = uia.combine(stack, AND_ARRAY, conditions)
        array = uia.object(stack, root, FIND_ALL, c.c_int(DESCENDANTS), condition)
        count = uia.out(array, ARRAY_LENGTH, c.c_int).value
        if not 0 <= count <= 32:
            raise Ambiguous
        return tuple(uia.object(stack, array, ARRAY_ELEMENT, c.c_int(i)) for i in range(count))

    def sole(self, matches):
        if len(matches) > 1:
            raise Ambiguous
        return matches[0] if matches else None

    def parent_is(self, stack, node, parent):
        return self.uia.same(self.uia.object(stack, self.walker, GET_PARENT, node), parent)

    def same_parent(self, stack, first, second):
        left = self.uia.object(stack, self.walker, GET_PARENT, first)
        right = self.uia.object(stack, self.walker, GET_PARENT, second)
        return self.uia.same(left, right)

    def shown(self, nodes):
        return tuple(node for node in nodes if not self.flag(node, CURRENT_OFFSCREEN))

    def this_pc(self, stack):
        bar = self.sole(self.shown(self.matches(stack, self.root, ((30011, "PART_BreadcrumbBar"),))))
        if bar:
            crumbs = self.shown(self.matches(stack, bar, roles=(ControlRole.SPLIT_BUTTON,)))
            return len(crumbs) == 1 and self.uia.named(crumbs[0], "This PC")
        toolbar = self.matches(stack, self.root, ((30005, "Address: This PC"),), (ControlRole.TOOL_BAR,))
        return bool(self.sole(self.shown(toolbar)))

    def explorer(self, stack):
        if not self.this_pc(stack):
            return None
        return self.local_documents(stack)

    def local_documents(self, stack):
        tree = self.sole(self.matches(stack, self.root, ((30011, "100"), (30005, "Navigation Pane")),
                                      (ControlRole.TREE,)))
        if not tree or self.flag(tree, CURRENT_OFFSCREEN):
            return None
        desktop = self.sole(tuple(node for node in self.matches(stack, tree, ((30005, "Desktop"),),
                                                                (ControlRole.TREE_ITEM,))
                                  if self.parent_is(stack, node, tree)))
        if not desktop:
            return None
        return self.sole(tuple(node for node in self.matches(stack, tree, ((30005, "Documents"),),
                                                            TARGET_ROLES[SemanticTarget.LOCAL_DOCUMENTS])
                               if self.parent_is(stack, node, desktop)))

    def settings(self, stack):
        location_roles = TARGET_ROLES[SemanticTarget.ACCESSIBILITY]
        page_roles = TARGET_ROLES[SemanticTarget.TEXT_SIZE]
        if self.sole(self.shown(self.matches(stack, self.root, ((30005, "Visual effects"),), page_roles))):
            target, name = SemanticTarget.TEXT_SIZE, "Text size"
        else:
            home = self.sole(self.shown(self.matches(stack, self.root, ((30005, "Home"),),
                                                    location_roles, selected=True)))
            system = self.sole(self.shown(self.matches(stack, self.root, ((30005, "System"),),
                                                      location_roles, selected=True)))
            if not home and not (system and self.sole(self.shown(self.matches(
                    stack, self.root, ((30005, "Display"),), page_roles)))):
                return None
            target, name = SemanticTarget.ACCESSIBILITY, "Accessibility"
        node = self.sole(self.matches(stack, self.root, ((30005, name),), TARGET_ROLES[target]))
        return self.candidate(stack, target, node, name), node

    def candidate(self, stack, target, node, expected_name):
        if not node:
            return None
        self.require_ancestry(stack, node)
        role = self.integer(node, CURRENT_ROLE)
        if (role not in TARGET_ROLES[target] or not self.uia.named(node, expected_name)
                or not self.flag(node, CURRENT_ENABLED) or self.flag(node, CURRENT_OFFSCREEN)):
            return None
        rect = self.uia.out(node, CURRENT_BOUNDS, w.RECT)
        if rect.left >= rect.right or rect.top >= rect.bottom:
            return None
        return SemanticCandidate(target, ControlRole(role), (rect.left, rect.top, rect.right, rect.bottom))

    def require_ancestry(self, stack, node):
        # Confirm the control-view ancestry stays inside the chosen provider root.
        ancestor = node
        for _ in range(24):
            if self.uia.same(ancestor, self.root):
                return
            if self.integer(ancestor, CURRENT_PID) != self.subject.pid or self.flag(ancestor, CURRENT_PASSWORD):
                raise ScopeLost
            ancestor = self.uia.object(stack, self.walker, GET_PARENT, ancestor)
        raise ScopeLost

    def scan(self, stack, surface):
        self.require_safe()
        if surface is Surface.EXPLORER:
            node = self.explorer(stack)
            result = self.candidate(stack, SemanticTarget.LOCAL_DOCUMENTS, node, "Documents"), node
        else:
            result = self.settings(stack)
        return result if result is not None and result[0] is not None else None


def discover(scope, guard):
    """Return matching stable candidates, with COM references kept inside this call."""
    with automation(guard) as uia, ExitStack() as stack:
        first = Discovery(uia, stack, scope)
        previous = first.scan(stack, scope.surface)
        second = Discovery(uia, stack, scope)
        fresh = second.scan(stack, scope.surface)
        if not uia.same(first.root, second.root):
            raise ScopeLost
        if previous is None and fresh is None:
            return ()
        if previous is None or fresh is None or previous[0] != fresh[0] or not uia.same(previous[1], fresh[1]):
            raise ScopeLost
        return (fresh[0],)
