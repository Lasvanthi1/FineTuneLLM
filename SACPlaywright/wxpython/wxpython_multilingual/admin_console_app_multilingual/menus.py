import wx
from environment import EnvDialog

_ = wx.GetTranslation


def build_menus(frame):
    bar = wx.MenuBar()

    frame._menu_items = []     # Store searchable menu items on frame


    # ---------------- Admin ----------------
    admin_menu = wx.Menu()

    # ----- User Management -----
    user_menu = wx.Menu()
    users = [
        _("Bulk User Create"),
        _("Bulk User Update"),
        _("Bulk User Delete"),
        _("Bulk User Deactivate")
    ]

    for u in users:
        item = user_menu.Append(wx.ID_ANY, u)
        frame.Bind(wx.EVT_MENU,
                   lambda e, t=u: frame.show_action_popup(t),
                   item)
        frame._menu_items.append((item, u))

    admin_menu.AppendSubMenu(user_menu, _("User Management"))

    # ----- Teams Management -----
    teams_menu = wx.Menu()
    teams = [
        _("Create Team"),
        _("Manage Teams"),
        _("Team Permissions")
    ]

    for t in teams:
        item = teams_menu.Append(wx.ID_ANY, t)
        frame.Bind(wx.EVT_MENU,
                   lambda e, x=t: frame.show_action_popup(x),
                   item)
        frame._menu_items.append((item, t))

    admin_menu.AppendSubMenu(teams_menu, _("Teams Management"))

    # ----- Content Management -----
    content_menu = wx.Menu()
    contents = [
        _("Upload Content"),
        _("Manage Content"),
        _("Content Approval")
    ]

    for c in contents:
        item = content_menu.Append(wx.ID_ANY, c)
        frame.Bind(wx.EVT_MENU,
                   lambda e, y=c: frame.show_action_popup(y),
                   item)
        frame._menu_items.append((item, c))

    admin_menu.AppendSubMenu(content_menu, _("Content Administration"))

    bar.Append(admin_menu, _("Admin"))

    # ---------------- Settings ----------------
    setting_menu = wx.Menu()

    setting_items = [
        _("General Settings"),
        _("Security"),
        _("Integrations")
    ]

    for s in setting_items:
        item = setting_menu.Append(wx.ID_ANY, s)
        frame.Bind(wx.EVT_MENU,
                   lambda e, y=s: frame.show_action_popup(y),
                   item)
        frame._menu_items.append((item, s))

    setting_menu.AppendSeparator()

    manage_tenants = setting_menu.Append(wx.ID_ANY, _("Manage SAC Tenants"))
    frame.Bind(wx.EVT_MENU, frame.open_sac_tenants, manage_tenants)
    frame._menu_items.append((manage_tenants, _("Manage SAC Tenants")))

    bar.Append(setting_menu, _("Settings"))

    # ---------------- Language ----------------
    lang_menu = wx.Menu()
    for code, label in [("en", "English"), ("fr", "French"), ("es", "Spanish")]:
        item = lang_menu.Append(wx.ID_ANY, _(label))
        frame.Bind(wx.EVT_MENU,
                   lambda e, c=code: frame.switch_lang(c),
                   item)
        frame._menu_items.append((item, label))

    bar.Append(lang_menu, _("Language"))

    frame.SetMenuBar(bar)
