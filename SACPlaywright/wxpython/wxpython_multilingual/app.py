import wx
import json
import os
from environment import EnvDialog

JSON_FILE = "environments.json"


class MainFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Environment Manager", size=(600, 400))
        self.create_menu()
        self.Show()

    def create_menu(self):
        menubar = wx.MenuBar()
        env_menu = wx.Menu()

        add_env = env_menu.Append(wx.ID_ANY, "Add Environment")
        self.Bind(wx.EVT_MENU, self.add_environment, add_env)
        env_menu.AppendSeparator()

        if os.path.exists(JSON_FILE):
            with open(JSON_FILE, "r") as f:
                for env in json.load(f):
                    item = env_menu.Append(wx.ID_ANY, env)
                    self.Bind(wx.EVT_MENU,
                              lambda e, n=env: self.open_environment(n),
                              item)

        menubar.Append(env_menu, "Environments")
        self.SetMenuBar(menubar)

    def add_environment(self, event):
        dlg = wx.TextEntryDialog(self, "Enter environment name:", "Add Environment")
        if dlg.ShowModal() == wx.ID_OK:
            env_name = dlg.GetValue().strip()
            if env_name:
                EnvDialog(self, env_name).ShowModal()
                self.create_menu()
        dlg.Destroy()

    def open_environment(self, env_name):
        EnvDialog(self, env_name).ShowModal()


if __name__ == "__main__":
    app = wx.App()
    MainFrame()
    app.MainLoop()
