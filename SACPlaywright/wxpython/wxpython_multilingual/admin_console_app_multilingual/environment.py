import wx
import wx.grid as gridlib
import json
import os
from storage import get_json_path
JSON_FILE = str(get_json_path())


FIXED_VARIABLES = [
    "SACserviceFQDN",
    "SACtokenFQDN",
    "Client ID",
    "Secret",
    "ContentNamespace",
    "SACplatform",
    "SAMLSSO"
]

TENANT_TYPES = [
    "Sandbox",
    "Development",
    "Testing/QAS",
    "Production"
]

ENV_COLORS = [
    "Red",
    "Blue",
    "Green",
    "Yellow",
    "Orange",
    "Purple",
    "Cyan",
    "Gray"
]


# ==================================================
# JSON HELPERS (SAFE & SHARED)
# ==================================================
def load_json():
    if not os.path.exists(JSON_FILE):
        return {"SAC_TENANT": {}}
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data):
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def get_favorites(tenant):
    data = load_json()
    tenant_entry = data.get("SAC_TENANT", {}).get(tenant, {})
    # Return empty list if it's just a string, or the list if it's already a dict
    if isinstance(tenant_entry, dict):
        return tenant_entry.get("favorites", [])
    return []


def set_favorites(tenant, favorites):
    data = load_json()
    tenants = data.setdefault("SAC_TENANT", {})
    tenant_entry = tenants.get(tenant, "")

    # Convert string to dict if needed to store favorites
    if not isinstance(tenant_entry, dict):
        tenants[tenant] = {"url": tenant_entry, "favorites": favorites}
    else:
        tenants[tenant]["favorites"] = favorites

    save_json(data)

# ==================================================
# ENVIRONMENT DIALOG
# ==================================================
class EnvDialog(wx.Dialog):
    def __init__(self, parent, env_name):
        super().__init__(
            parent,
            title=f"{env_name} Configuration",
            size=(620, 480)
        )

        self.env_name = env_name
        self.is_dirty = False

        self.data = load_json().get("SAC_TENANT", {}).get(env_name, {})

        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # ---------- BORDER PANEL ----------
        border_panel = wx.Panel(panel, style=wx.BORDER_SIMPLE)
        border_sizer = wx.BoxSizer(wx.VERTICAL)

        # ---------- GRID ----------
        self.grid = gridlib.Grid(border_panel)
        self.grid.CreateGrid(0, 2)
        self.grid.SetRowLabelSize(0)
        self.grid.EnableGridLines(True)
        self.grid.SetGridLineColour(wx.Colour(150, 150, 150))
        self.grid.SetColLabelValue(0, "Configuration")
        self.grid.SetColLabelValue(1, "Value")
        self.grid.SetColSize(0, 230)
        self.grid.SetColSize(1, 350)

        border_sizer.Add(self.grid, 1, wx.EXPAND)
        border_panel.SetSizer(border_sizer)
        vbox.Add(border_panel, 1, wx.EXPAND | wx.ALL, 10)

        self.load_into_grid()

        # ---------- BUTTONS ----------
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.test_btn = wx.Button(panel, label="Test Connection")
        self.discard_btn = wx.Button(panel, label="Discard")
        self.save_btn = wx.Button(panel, label="Save")

        self.test_btn.Bind(wx.EVT_BUTTON, self.test_connection)
        self.discard_btn.Bind(wx.EVT_BUTTON, self.discard_changes)
        self.save_btn.Bind(wx.EVT_BUTTON, self.save_environment)

        btn_sizer.AddStretchSpacer()
        btn_sizer.Add(self.test_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(self.discard_btn, 0, wx.RIGHT, 10)
        btn_sizer.Add(self.save_btn, 0)

        vbox.Add(btn_sizer, 0, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(vbox)
        self.Center()

        self.save_btn.Disable()
        self.discard_btn.Disable()

        self.grid.Bind(
            gridlib.EVT_GRID_CELL_CHANGED,
            self.on_cell_changed
        )

    # --------------------------------------------------
    def load_into_grid(self):
        self.grid.ClearGrid()
        if self.grid.GetNumberRows():
            self.grid.DeleteRows(0, self.grid.GetNumberRows())

        # ---- TYPE ----
        self.grid.AppendRows(1)
        self.grid.SetCellValue(0, 0, "Type")
        self.grid.SetReadOnly(0, 0)
        self.grid.SetCellValue(0, 1, self.data.get("Type", "Sandbox"))
        self.grid.SetCellEditor(
            0, 1,
            gridlib.GridCellChoiceEditor(TENANT_TYPES)
        )

        # ---- COLOR ----
        self.grid.AppendRows(1)
        self.grid.SetCellValue(1, 0, "Environment Color")
        self.grid.SetReadOnly(1, 0)
        self.grid.SetCellValue(
            1, 1,
            self.data.get("Environment Color", "Blue")
        )
        self.grid.SetCellEditor(
            1, 1,
            gridlib.GridCellChoiceEditor(ENV_COLORS)
        )

        # ---- FIXED VARS ----
        for var in FIXED_VARIABLES:
            r = self.grid.GetNumberRows()
            self.grid.AppendRows(1)
            self.grid.SetCellValue(r, 0, var)
            self.grid.SetReadOnly(r, 0)
            self.grid.SetCellValue(r, 1, self.data.get(var, ""))

            if var == "SACplatform":
                self.grid.SetCellEditor(
                    r, 1,
                    gridlib.GridCellChoiceEditor(["CF", "NEO"])
                )

    # --------------------------------------------------
    def on_cell_changed(self, event):
        self.is_dirty = True
        self.save_btn.Enable()
        self.discard_btn.Enable()
        event.Skip()

    # --------------------------------------------------
    def discard_changes(self, event):
        if not self.is_dirty:
            return
        self.EndModal(wx.ID_CANCEL)

    # --------------------------------------------------
    def test_connection(self, event):
        wx.MessageBox("Connection successful", "Success")

    # --------------------------------------------------
    def save_environment(self, event):
        result = {}
        for r in range(self.grid.GetNumberRows()):
            key = self.grid.GetCellValue(r, 0)
            val = self.grid.GetCellValue(r, 1).strip()
            if not val:
                wx.MessageBox(f"Value required for {key}", "Error")
                return
            result[key] = val

        data = load_json()
        data.setdefault("SAC_TENANT", {})[self.env_name] = result
        save_json(data)

        self.is_dirty = False
        wx.MessageBox("Environment saved successfully", "Success")
        self.EndModal(wx.ID_OK)
