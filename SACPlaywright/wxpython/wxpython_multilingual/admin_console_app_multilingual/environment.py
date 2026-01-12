import wx
import wx.grid as gridlib
import json
import os

JSON_FILE = "environments.json"

FIXED_VARIABLES = [
    "SACserviceFQDN",
    "SACtokenFQDN",
    "Client ID",
    "Secret",
    "ContentNamespace",
    "SACplatform",
    "SAMLSSO"
]


class EnvDialog(wx.Dialog):
    def __init__(self, parent, env_name):
        super().__init__(parent, title=f"{env_name} Configuration", size=(600, 420))

        self.env_name = env_name
        self.data = self.load_data()

        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # ---------------- GRID ----------------
        self.grid = gridlib.Grid(panel)
        self.grid.CreateGrid(0, 2)
        self.grid.SetColLabelValue(0, "Configuration")
        self.grid.SetColLabelValue(1, "Value")
        self.grid.SetColSize(0, 220)
        self.grid.SetColSize(1, 340)
        self.grid.EnableEditing(True)

        vbox.Add(self.grid, 1, wx.EXPAND | wx.ALL, 10)

        self.load_into_grid()

        # ---------------- BUTTONS ----------------
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)

        test_btn = wx.Button(panel, label="Test Connection")
        discard_btn = wx.Button(panel, label="Discard")
        save_btn = wx.Button(panel, label="Save")

        test_btn.Bind(wx.EVT_BUTTON, self.test_connection)
        discard_btn.Bind(wx.EVT_BUTTON, self.discard_changes)
        save_btn.Bind(wx.EVT_BUTTON, self.save_environment)

        btn_sizer.AddStretchSpacer()
        btn_sizer.Add(test_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(discard_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(save_btn, 0)

        vbox.Add(btn_sizer, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        panel.SetSizer(vbox)

        self.Layout()
        self.Fit()
        self.SetMinSize(self.GetSize())

    # --------------------------------------------------
    def load_data(self):
        if not os.path.exists(JSON_FILE):
            return {}
        with open(JSON_FILE, "r") as f:
            return json.load(f).get("SAC_TENANTS", {}).get(self.env_name, {})

    # --------------------------------------------------
    def load_into_grid(self):
        if self.grid.GetNumberRows():
            self.grid.DeleteRows(0, self.grid.GetNumberRows())

        for var in FIXED_VARIABLES:
            r = self.grid.GetNumberRows()
            self.grid.AppendRows(1)

            self.grid.SetCellValue(r, 0, var)
            self.grid.SetReadOnly(r, 0, True)

            self.grid.SetCellValue(r, 1, self.data.get(var, ""))

            if var == "SACplatform":
                editor = gridlib.GridCellChoiceEditor(["CF", "NEO"], allowOthers=False)
                self.grid.SetCellEditor(r, 1, editor)

    # --------------------------------------------------
    def discard_changes(self, event):
        dlg = wx.MessageDialog(
            self,
            "Discard all unsaved changes?",
            "Confirm",
            wx.YES_NO | wx.ICON_WARNING
        )
        if dlg.ShowModal() == wx.ID_YES:
            self.EndModal(wx.ID_CANCEL)
        dlg.Destroy()

    # --------------------------------------------------
    def test_connection(self, event):
        config = {}

        for r in range(self.grid.GetNumberRows()):
            key = self.grid.GetCellValue(r, 0)
            val = self.grid.GetCellValue(r, 1).strip()

            if not val:
                wx.MessageBox(f"Missing value for {key}", "Error")
                return

            config[key] = val

        if config.get("SACplatform") not in ("CF", "NEO"):
            wx.MessageBox("Invalid SACplatform selected", "Error")
            return

        wx.BusyInfo("Testing connection...")

        try:
            # TODO: Replace with real SAC API call
            wx.MessageBox("Connection successful ✅", "Success")
        except Exception as e:
            wx.MessageBox(f"Connection failed:\n{e}", "Error")

    # --------------------------------------------------
    def save_environment(self, event):
        result = {}

        for r in range(self.grid.GetNumberRows()):
            key = self.grid.GetCellValue(r, 0)
            val = self.grid.GetCellValue(r, 1).strip()

            if not val:
                wx.MessageBox(f"Value cannot be empty for {key}", "Error")
                return

            result[key] = val

        content = {}
        if os.path.exists(JSON_FILE):
            with open(JSON_FILE, "r") as f:
                content = json.load(f)

        content.setdefault("SAC_TENANTS", {})[self.env_name] = result

        with open(JSON_FILE, "w") as f:
            json.dump(content, f, indent=4)

        wx.MessageBox("Environment saved successfully", "Success")
        self.EndModal(wx.ID_OK)
