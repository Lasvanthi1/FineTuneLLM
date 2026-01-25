import wx
from frame import AdminFrame
from storage import ensure_json_exists
ensure_json_exists()

class AdminApp(wx.App):
    def OnInit(self):
        frame = AdminFrame()
        frame.Show()
        return True

if __name__ == "__main__":
    app = AdminApp()
    app.MainLoop()


