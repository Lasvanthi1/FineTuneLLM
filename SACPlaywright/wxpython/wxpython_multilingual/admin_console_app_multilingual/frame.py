import wx
from locale_manager import LocaleManager
from menus import build_menus
from environment import EnvDialog
from tenant_manager import TenantManager


_ = wx.GetTranslation

class AdminFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title=_("Admin Console"), size=(600, 400))

        self.locale_mgr = LocaleManager()
        self.lang = "en"
        self.locale_mgr.set_language(self.lang)

        build_menus(self)
        self.Bind(wx.EVT_CLOSE, self.on_close)

        self.statusbar = self.CreateStatusBar()
        self.statusbar.SetStatusText("Ready")

        panel = wx.Panel(self)
        txt = wx.StaticText(panel, label=_("Welcome to Admin Console"))
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(txt, 0, wx.ALL | wx.CENTER, 20)
        panel.SetSizer(sizer)

    def switch_lang(self, code):
        if code == self.lang:
            return
        self.lang = code
        self.locale_mgr.set_language(code)
        build_menus(self)
        self.SetTitle(_("Admin Console"))
        self.statusbar.SetStatusText(f"Language changed to {code.upper()}")

    def show_action_popup(self, text):
        dlg = wx.MessageDialog(
            self,
            f"Action selected: {text}",
            "Action",
            wx.OK | wx.ICON_INFORMATION
        )
        dlg.ShowModal()
        dlg.Destroy()

    def open_sac_tenants(self, event):
        dlg = TenantManager(self)
        dlg.ShowModal()
        dlg.Destroy()

    def on_close(self, event):
        dlg = wx.MessageDialog(
            self, _("Exit application?"),
            _("Confirm Exit"), wx.OK | wx.CANCEL
        )
        if dlg.ShowModal() == wx.ID_OK:
            self.Destroy()
        dlg.Destroy()
