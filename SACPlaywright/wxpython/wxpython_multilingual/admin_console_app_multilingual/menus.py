import wx
_ = wx.GetTranslation

def build_menus(frame):
    bar = wx.MenuBar()

    user = wx.Menu()
    user.Append(wx.ID_ANY, _("Bulk User Create"))
    user.Append(wx.ID_ANY, _("Bulk User Update"))
    user.Append(wx.ID_ANY, _("Bulk User Delete"))
    user.Append(wx.ID_ANY, _("Bulk User Deactivate"))
    bar.Append(user, _("User Management"))

    team = wx.Menu()
    team.Append(wx.ID_ANY, _("Create Team"))
    team.Append(wx.ID_ANY, _("Manage Teams"))
    team.Append(wx.ID_ANY, _("Team Permissions"))
    bar.Append(team, _("Teams Management"))

    content = wx.Menu()
    content.Append(wx.ID_ANY, _("Upload Content"))
    content.Append(wx.ID_ANY, _("Manage Content"))
    content.Append(wx.ID_ANY, _("Content Approval"))
    bar.Append(content, _("Content Administration"))

    settings = wx.Menu()
    settings.Append(wx.ID_ANY, _("General Settings"))
    settings.Append(wx.ID_ANY, _("Security"))
    settings.Append(wx.ID_ANY, _("Integrations"))
    bar.Append(settings, _("Settings"))

    lang = wx.Menu()
    for code, label in [("en", "English"), ("fr", "French"), ("es", "Spanish")]:
        item = lang.Append(wx.ID_ANY, _(label))
        frame.Bind(wx.EVT_MENU, lambda e, c=code: frame.switch_lang(c), item)

    bar.Append(lang, _("Language"))
    frame.SetMenuBar(bar)
