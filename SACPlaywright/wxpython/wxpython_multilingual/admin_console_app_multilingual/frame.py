import wx
from locale_manager import LocaleManager
from menus import build_menus
from dashboard import Dashboard
from tenant_manager import TenantManager

import json

COLOR_MAP = {
    "Red": wx.Colour(220, 53, 69),
    "Blue": wx.Colour(13, 110, 253),
    "Green": wx.Colour(25, 135, 84),
    "Yellow": wx.Colour(255, 193, 7),
    "Orange": wx.Colour(253, 126, 20),
    "Purple": wx.Colour(111, 66, 193),
    "Cyan": wx.Colour(13, 202, 240),
    "Gray": wx.Colour(108, 117, 125)
}


from storage import get_json_path
JSON_FILE = str(get_json_path())
_ = wx.GetTranslation

class AdminFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title=_("Admin Console"), size=(600, 400))

        self.locale_mgr = LocaleManager()
        self.lang = "en"
        self.locale_mgr.set_language(self.lang)

        build_menus(self)

        self.menu_bar = self.GetMenuBar()
        env_color = self.get_active_tenant_color()
        if self.menu_bar and env_color:
            self.menu_bar.SetBackgroundColour(env_color)
            self.menu_bar.Refresh()

        self.Bind(wx.EVT_CLOSE, self.on_close)

        self.statusbar = self.CreateStatusBar()
        self.statusbar.SetStatusText("Ready")
        if env_color:
            self.statusbar.SetBackgroundColour(env_color)
            self.statusbar.SetForegroundColour(wx.WHITE)

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        self.main_panel = panel
        self.main_sizer = sizer

        header = self.create_header_bar(panel)
        self.header_panel = header
        sizer.Add(header, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 5)



        # Dashboard ✅ create before calling dashboard methods
        self.dashboard = Dashboard(panel)
        sizer.Add(self.dashboard, 1, wx.EXPAND)

        panel.SetSizer(sizer)

        tenant = None  # Initialize to prevent UnboundLocalError
        if hasattr(self, "tenant_choice") and self.tenant_choice:
            tenant = self.tenant_choice.GetStringSelection()

        if tenant and tenant != "+ Add Tenant":
            self.active_tenant = tenant
            self.apply_environment_color(tenant)
            self.dashboard.notify_tenant_change_from_dashboard(tenant)
        else:
            # Fallback logic if no tenant is selected in the dropdown
            tenants = self.load_tenants()
            if tenants:
                self.active_tenant = tenants[0]
                self.apply_environment_color(tenants[0])
                self.dashboard.notify_tenant_change_from_dashboard(tenants[0])
            else:
                # Handle the case where there are absolutely no tenants
                self.active_tenant = None
                self.reset_environment_ui()

        self.Center()

    def on_search(self, event):
        query = self.search_ctrl.GetValue()

        if hasattr(self, "dashboard"):
            self.dashboard.filter_items(query)

        self.filter_menu_items(query)

    def on_tenant_change(self, event):
        sel = self.tenant_choice.GetStringSelection()
        if sel == "+ Add Tenant":
            self.open_sac_tenants(None)
            return

        tenant = sel
        self.active_tenant = tenant  # track active tenant on frame

        # 1) Clear search bar
        if hasattr(self, "search_ctrl"):
            self.search_ctrl.SetValue("")

        # 2) Reset dashboard tiles (shows all)
        if hasattr(self, "dashboard"):
            self.dashboard.filter_items("")

        # 3) Reset menu items
        if hasattr(self, "filter_menu_items"):
            self.filter_menu_items("")

        # 4) Apply environment color
        self.apply_environment_color(tenant)

        # 5) IMPORTANT: notify dashboard with tenant name
        if hasattr(self, "dashboard"):
            #self.dashboard.on_tenant_changed(tenant)
            self.dashboard.notify_tenant_change_from_dashboard(tenant)

    def refresh_tenant_dropdown(self):
        choice = None
        try:
            choice = getattr(self, "tenant_choice", None)
            if choice:
                    # Accessing methods can raise if underlying C++ object is deleted
                choice.GetCount()
        except RuntimeError:
            choice = None
            self.tenant_choice = None

        if choice is None:
            choice = self.FindWindowByName("tenant_choice")
            self.tenant_choice = choice
            # If header currently has no dropdown (button-only mode), rebuild header
        if self.tenant_choice is None:
            if hasattr(self, "refresh_header"):
                self.refresh_header()
            return

        parent = self.tenant_choice.GetParent()
        sizer = parent.GetSizer()
        tenants = self.load_tenants()

        # Keep current selection if possible
        current = self.tenant_choice.GetStringSelection()

        self.tenant_choice.Clear()
        self.tenant_choice.Show()
        self.tenant_choice.Enable()

        parent = self.tenant_choice.GetParent()
        sizer = parent.GetSizer()

        tenants = self.load_tenants()

        # ---------- NO TENANTS ----------
        # ---------- NO TENANTS ----------
        if not tenants:
            self.reset_environment_ui()

            # Hide/disable tenant dropdown
            self.tenant_choice.Append("+ Add Tenant")
            self.tenant_choice.SetSelection(0)
            parent.Layout()

            # Ensure "+ Add Tenant" button exists and is enabled
            if not hasattr(self, "add_tenant_btn") or self.add_tenant_btn is None:
                self.add_tenant_btn = wx.Button(parent, label="+ Add Tenant")
                self.add_tenant_btn.Bind(wx.EVT_BUTTON, self.open_sac_tenants)
                sizer.Add(self.add_tenant_btn, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)
            else:
                # If it already exists, make sure it's in the sizer (in case it was detached)
                sizer.Add(self.add_tenant_btn, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)

            self.add_tenant_btn.Enable()
            self.add_tenant_btn.Show()

            parent.Layout()
            parent.Refresh()
            return

        # ---------- TENANTS AVAILABLE ----------
        if hasattr(self, "add_tenant_btn"):
            self.add_tenant_btn.Hide()

        self.tenant_choice.AppendItems(tenants)

        # Select previous tenant if still exists, else first
        if current and current in tenants:
            self.tenant_choice.SetStringSelection(current)
            selected = current
        else:
            self.tenant_choice.SetSelection(0)
            selected = self.tenant_choice.GetString(0)

        self.apply_environment_color(selected)
        parent.Layout()

    def open_tenant_manager(self, event):
        from tenant_manager import TenantManager
        dlg = TenantManager(self)
        dlg.ShowModal()
        dlg.Destroy()
        self.refresh_tenant_dropdown()

        # Refresh header after tenant is added
        self.refresh_header()

    def filter_menu_items(self, query):
        query = query.lower().strip()

        for item, label in getattr(self, "_menu_items", []):
            if query == "" or query in label.lower():
                item.Enable(True)
            else:
                item.Enable(False)

    def refresh_header(self):
        # Destroy ONLY the header panel
        if hasattr(self, "header_panel") and self.header_panel:
            self.header_panel.Destroy()

        # IMPORTANT: old controls inside header are now invalid
        self.header_panel = None
        self.tenant_choice = None
        if hasattr(self, "add_tenant_btn"):
            self.add_tenant_btn = None

        # Rebuild header using stored main panel/sizer
        header = self.create_header_bar(self.main_panel)
        self.header_panel = header
        self.main_sizer.Insert(0, header, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 5)

        self.main_panel.Layout()
        self.Layout()

    def create_header_bar(self, parent):
        header_panel = wx.Panel(parent)
        header_sizer = wx.BoxSizer(wx.HORIZONTAL)

        header_sizer.AddStretchSpacer(1)

        # --- Search Bar ---
        self.search_ctrl = wx.SearchCtrl(header_panel, style=wx.TE_PROCESS_ENTER, size=(300, -1))
        self.search_ctrl.SetHint("Search...")
        self.search_ctrl.Bind(wx.EVT_TEXT, self.on_search)
        header_sizer.Add(self.search_ctrl, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 8)

        header_sizer.AddStretchSpacer(1)

        # --- Tenant Selector Logic ---
        tenants = self.load_tenants()
        self.tenant_choice = None

        if tenants:
            self.tenant_choice = wx.Choice(header_panel, choices=tenants)
            self.tenant_choice.SetSelection(0)
            self.tenant_choice.SetName("tenant_choice")
            self.tenant_choice.Bind(wx.EVT_CHOICE, self.on_tenant_change)
            header_sizer.Add(self.tenant_choice, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)
        else:
            # This button appears only when the JSON/list is empty
            add_btn = wx.Button(header_panel, label="+ Add Tenant")
            # Use the existing method that calls TenantManager
            add_btn.Bind(wx.EVT_BUTTON, lambda e: self.open_manage_tenant_dialog())
            header_sizer.Add(add_btn, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)
        header_panel.SetSizer(header_sizer)
        return header_panel

    def load_tenants(self):
        try:
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            tenants = list(data.get("SAC_TENANT", {}).keys())
            tenants.sort(key=lambda s: s.lower())
            return tenants
        except Exception:
            return []

    def get_active_tenant_color(self):
        """
        Returns wx.Colour based on Environment Color of a tenant
        """
        try:
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            tenants = data.get("SAC_TENANT", {})
            if not tenants:
                return None

            tenant_data = next(iter(tenants.values()))
            color_name = tenant_data.get("Environment Color")

            return COLOR_MAP.get(color_name)
        except Exception:
            return None

    def show_action_popup(self, text):
        wx.MessageBox(text, "Action")

    def switch_lang(self, code):
        self.locale_mgr.set_language(code)
        wx.MessageBox("Restart app to apply language", "Info")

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
        self.open_manage_tenant_dialog()

    def open_manage_tenant_dialog(self):
        from tenant_manager import TenantManager
        # 1) Remember current tenant before dialog
        previous = getattr(self, "active_tenant", None)

        dlg = TenantManager(self, active_tenant=previous)
        dlg.ShowModal()
        dlg.Destroy()

        # 2) Rebuild header (button/dropdown) based on latest JSON
        self.refresh_header()

        # 3) Reload tenants and restore selection
        tenants = self.load_tenants()
        if not tenants:
            self.active_tenant = None
            self.reset_environment_ui()
            return

        # Keep previous tenant if still exists; else pick first
        if previous in tenants:
            self.active_tenant = previous
        else:
            self.active_tenant = tenants[0]

        # 4) Update dropdown selection safely (new control after refresh_header)
        choice = self.FindWindowByName("tenant_choice")
        if choice:
            choice.SetItems(tenants)
            choice.SetStringSelection(self.active_tenant)

        # 5) Apply color + notify dashboard
        self.apply_environment_color(self.active_tenant)
        if hasattr(self, "dashboard"):
            self.dashboard.notify_tenant_change_from_dashboard(self.active_tenant)

    def reset_environment_ui(self):
        default_bg = wx.SystemSettings.GetColour(wx.SYS_COLOUR_3DFACE)
        choice = getattr(self, "tenant_choice", None)
        if choice:
            choice.Clear()
            choice.SetBackgroundColour(default_bg)
            choice.SetForegroundColour(wx.BLACK)

        # Status bar
        if hasattr(self, "statusbar") and self.statusbar:
            self.statusbar.SetBackgroundColour(default_bg)
            self.statusbar.SetForegroundColour(wx.BLACK)
            self.statusbar.Refresh()

        # Menu panel (custom)
        if hasattr(self, "menu_panel"):
            self.menu_panel.SetBackgroundColour(default_bg)
            self.menu_panel.Refresh()

            # Tenant dropdown safety
            if hasattr(self, "tenant_choice") and self.tenant_choice is not None:
                self.tenant_choice.Clear()
                self.tenant_choice.SetBackgroundColour(default_bg)
                self.tenant_choice.SetForegroundColour(wx.BLACK)

        # Clear search
        if hasattr(self, "search_ctrl") and self.search_ctrl:
            self.search_ctrl.SetValue("")

        # Reset dashboard + menu
        if hasattr(self, "dashboard") and self.dashboard:
            self.dashboard.filter_items("")

        if hasattr(self, "filter_menu_items"):
            self.filter_menu_items("")

    def on_close(self, event):
        dlg = wx.MessageDialog(
            self, _("Exit application?"),
            _("Confirm Exit"), wx.OK | wx.CANCEL
        )
        if dlg.ShowModal() == wx.ID_OK:
            self.Destroy()
        dlg.Destroy()

    def get_tenant_env_color(self, tenant_name):
        try:
            with open(JSON_FILE, "r") as f:
                data = json.load(f)

            tenant = data.get("SAC_TENANT", {}).get(tenant_name, {})
            color_name = tenant.get("Environment Color")

            return COLOR_MAP.get(color_name)
        except Exception:
            return None

    def apply_environment_color(self, tenant_name):
        color = self.get_tenant_env_color(tenant_name)
        if not color:
            return

        # ---- Menu bar ----
        self.menu_bar = self.GetMenuBar()
        if hasattr(self, "menu_bar"):
            self.menu_bar.SetBackgroundColour(color)
            self.menu_bar.Refresh()

        # ---- Status bar ----
        if self.statusbar:
            self.statusbar.SetBackgroundColour(color)
            self.statusbar.SetForegroundColour(wx.WHITE)
            self.statusbar.Refresh()
            self.statusbar.Update()

        # ---- Tenant dropdown ----
        if hasattr(self, "tenant_choice"):
            self.tenant_choice.SetBackgroundColour(color)
            self.tenant_choice.SetForegroundColour(wx.WHITE)
            self.statusbar.Refresh()
            self.statusbar.Update()
