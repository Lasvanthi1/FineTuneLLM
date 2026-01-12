import wx
from frame import AdminFrame

class AdminApp(wx.App):
    def OnInit(self):
        frame = AdminFrame()
        frame.Show()
        return True

if __name__ == "__main__":
    app = AdminApp()
    app.MainLoop()


