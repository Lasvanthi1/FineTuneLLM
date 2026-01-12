import wx
from environment import EnvDialog

_ = wx.GetTranslation

def build_menus(frame):
    bar = wx.MenuBar()
    admin_menu = wx.Menu()  #initial heading
    #user management
    user = wx.Menu()
    users = [
        _("Bulk User Create"),
        _("Bulk User Update"),
        _("Bulk User Delete"),
        _("Bulk User Deactivate")
    ]
    for u in users:
        item = user.Append(wx.ID_ANY, u)
        frame.Bind(wx.EVT_MENU,
                   lambda e, t=u: frame.show_action_popup(t),
                   item)

    admin_menu.AppendSubMenu(user, _("User Management"))
    #_____ Teams management ________
    teams_menu = wx.Menu()
    teams = [_("Create Team"), _("Manage Teams"), _("Team Permissions")]
    for t in teams:
        item = teams_menu.Append(wx.ID_ANY, t)
        frame.Bind(wx.EVT_MENU,
                   lambda e, x=t: frame.show_action_popup(x),
                   item)
    admin_menu.AppendSubMenu(teams_menu, _("Teams Management"))
    #_________ Content management _________
    content_menu = wx.Menu()
    contents = [_("Upload Content"), _("Manage Content"), _("Content Approval")]
    for c in contents:
        item = content_menu.Append(wx.ID_ANY, c)
        frame.Bind(wx.EVT_MENU,
                   lambda e, y=c: frame.show_action_popup(y),
                   item)
    admin_menu.AppendSubMenu(content_menu, _("Content Administration"))
    bar.Append(admin_menu, _("Admin"))
    # -------- Settings --------
    setting_menu = wx.Menu()

    setting_items = [_("General Settings"), _("Security"), _("Integrations")]
    for c in setting_items:
        item = setting_menu.Append(wx.ID_ANY, c)
        frame.Bind(wx.EVT_MENU,
                   lambda e, y=c: frame.show_action_popup(y),
                   item)

    setting_menu.AppendSeparator()

    manage_tenants = setting_menu.Append(wx.ID_ANY, _("Manage SAC Tenants"))
    frame.Bind(wx.EVT_MENU, frame.open_sac_tenants, manage_tenants)

    bar.Append(setting_menu, _("Settings"))

    #_______Language_______
    lang = wx.Menu()
    for code, label in [("en", "English"), ("fr", "French"), ("es", "Spanish")]:
        item = lang.Append(wx.ID_ANY, _(label))
        frame.Bind(wx.EVT_MENU, lambda e, c=code: frame.switch_lang(c), item)
    bar.Append(lang, _("Language"))

    frame.SetMenuBar(bar)
