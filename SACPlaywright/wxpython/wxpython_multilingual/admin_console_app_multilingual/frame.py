import wx
from locale_manager import LocaleManager
from menus import build_menus

_ = wx.GetTranslation

class AdminFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title=_("Admin Console"), size=(600, 400))

        self.locale_mgr = LocaleManager()
        self.lang = "en"
        self.locale_mgr.set_language(self.lang)

        build_menus(self)
        self.Bind(wx.EVT_CLOSE, self.on_close)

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

    def on_close(self, event):
        dlg = wx.MessageDialog(
            self, _("Exit application?"),
            _("Confirm Exit"), wx.OK | wx.CANCEL
        )
        if dlg.ShowModal() == wx.ID_OK:
            self.Destroy()
        dlg.Destroy()
