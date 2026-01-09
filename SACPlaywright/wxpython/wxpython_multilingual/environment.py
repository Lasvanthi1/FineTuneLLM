import wx
import wx.grid as gridlib
import json
import os

JSON_FILE = "environments.json"


class EnvDialog(wx.Dialog):
    def __init__(self, parent, env_name):
        super().__init__(parent, title=f"{env_name} Configuration", size=(500, 400))
        self.env_name = env_name
        self.data = self.load_data()

        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        self.grid = gridlib.Grid(panel)
        self.grid.CreateGrid(0, 2)
        self.grid.SetColLabelValue(0, "Variable")
        self.grid.SetColLabelValue(1, "Value")
        self.grid.EnableEditing(True)

        vbox.Add(self.grid, 1, wx.EXPAND | wx.ALL, 10)
        self.load_into_grid()

        btns = wx.BoxSizer(wx.HORIZONTAL)

        add_btn = wx.Button(panel, label="Add Variable")
        del_btn = wx.Button(panel, label="Delete Variable")
        save_btn = wx.Button(panel, label="Save")

        add_btn.Bind(wx.EVT_BUTTON, self.add_variable)
        del_btn.Bind(wx.EVT_BUTTON, self.delete_variable)
        save_btn.Bind(wx.EVT_BUTTON, self.save_environment)

        for b in (add_btn, del_btn, save_btn):
            btns.Add(b, 0, wx.ALL, 5)

        vbox.Add(btns, 0, wx.ALIGN_CENTER)
        panel.SetSizer(vbox)

    def load_data(self):
        if not os.path.exists(JSON_FILE):
            return {}
        with open(JSON_FILE, "r") as f:
            return json.load(f).get(self.env_name, {})

    def load_into_grid(self):
        if self.grid.GetNumberRows():
            self.grid.DeleteRows(0, self.grid.GetNumberRows())

        for k, v in self.data.items():
            r = self.grid.GetNumberRows()
            self.grid.AppendRows(1)
            self.grid.SetCellValue(r, 0, k)
            self.grid.SetCellValue(r, 1, v)
            self.grid.SetReadOnly(r, 0, True)

    def add_variable(self, event):
        r = self.grid.GetNumberRows()
        self.grid.AppendRows(1)
        self.grid.SetCellValue(r, 0, "new_variable")
        self.grid.SetCellValue(r, 1, "")
        self.grid.SetReadOnly(r, 0, False)
        self.grid.SetGridCursor(r, 0)

    def delete_variable(self, event):
        rows = self.grid.GetSelectedRows()
        if not rows:
            wx.MessageBox("Select a variable to delete", "Error")
            return
        self.grid.DeleteRows(rows[0], 1)

    def save_environment(self, event):
        result = {}
        for r in range(self.grid.GetNumberRows()):
            var = self.grid.GetCellValue(r, 0).strip()
            val = self.grid.GetCellValue(r, 1).strip()
            if not var or not val:
                wx.MessageBox("Variable or value cannot be empty", "Error")
                return
            result[var] = val

        content = {}
        if os.path.exists(JSON_FILE):
            with open(JSON_FILE, "r") as f:
                content = json.load(f)

        content[self.env_name] = result
        with open(JSON_FILE, "w") as f:
            json.dump(content, f, indent=4)

        wx.MessageBox("Environment saved successfully", "Success")
        self.EndModal(wx.ID_OK)
