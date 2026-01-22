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



_ = wx.GetTranslation

class AdminFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title=_("Admin Console"), size=(600, 400))

        self.locale_mgr = LocaleManager()
        self.lang = "en"
        self.locale_mgr.set_language(self.lang)

        build_menus(self)
        # Apply environment color to menu bar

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

        tenants = self.load_tenants()
        if tenants:
            self.apply_environment_color(tenants[0])

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # 🔥 Header bar (search + tenant)
        header = self.create_header_bar(panel)
        sizer.Add(header, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 5)

        # Dashboard
        self.dashboard = Dashboard(panel)
        sizer.Add(self.dashboard, 1, wx.EXPAND)


        panel.SetSizer(sizer)

        self.Center()

    def on_search(self, event):
        query = self.search_ctrl.GetValue()

        if hasattr(self, "dashboard"):
            self.dashboard.filter_items(query)

        self.filter_menu_items(query)

    def on_tenant_change(self, event):
        tenant = self.tenant_choice.GetStringSelection()

        # 1️⃣ Clear search bar
        if hasattr(self, "search_ctrl"):
            self.search_ctrl.SetValue("")

        # 2️⃣ Reset dashboard tiles
        if hasattr(self, "dashboard"):
            self.dashboard.filter_items("")

        # 3️⃣ Reset menu items
        if hasattr(self, "filter_menu_items"):
            self.filter_menu_items("")

        # 4️⃣ Apply environment color
        self.apply_environment_color(tenant)

        if hasattr(self, "dashboard"):
            self.dashboard.on_tenant_changed()

    def refresh_tenant_dropdown(self):
        parent = self.tenant_choice.GetParent()
        sizer = parent.GetSizer()

        tenants = self.load_tenants()

        # ---------- NO TENANTS ----------
        if not tenants:
            self.reset_environment_ui()

            self.tenant_choice.Clear()
            self.tenant_choice.Hide()
            self.tenant_choice.Disable()

            if not hasattr(self, "add_tenant_btn"):
                self.add_tenant_btn = wx.Button(parent, label="+ Add Tenant")
                self.add_tenant_btn.Bind(wx.EVT_BUTTON, self.open_sac_tenants)
                sizer.Add(self.add_tenant_btn, 0,
                          wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)

            self.add_tenant_btn.Show()
            parent.Layout()
            return

        # ---------- FIRST OR MORE TENANTS ----------
        # Hide Add Tenant button if visible
        if hasattr(self, "add_tenant_btn"):
            self.add_tenant_btn.Hide()

        # Prepare dropdown safely
        self.tenant_choice.Enable()
        self.tenant_choice.Show()

        self.tenant_choice.Clear()
        self.tenant_choice.AppendItems(tenants)

        # Always select first tenant safely
        self.tenant_choice.SetSelection(0)
        selected = self.tenant_choice.GetString(0)

        # Apply UI state
        self.apply_environment_color(selected)

        parent.Layout()

    def open_tenant_manager(self, event):
        from tenant_manager import TenantManager
        dlg = TenantManager(self)
        dlg.ShowModal()
        dlg.Destroy()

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
        self.GetChildren()[0].Destroy()  # remove old header
        header = self.create_header_bar(self.GetChildren()[0].GetParent())
        self.GetSizer().Insert(0, header, 0, wx.EXPAND | wx.ALL, 5)
        self.Layout()

    def create_header_bar(self, parent):
        header_panel = wx.Panel(parent)
        header_sizer = wx.BoxSizer(wx.HORIZONTAL)

        # -------- Left spacer --------
        header_sizer.AddStretchSpacer(1)

        # -------- Search Bar (CENTER) --------
        self.search_ctrl = wx.SearchCtrl(
            header_panel,
            style=wx.TE_PROCESS_ENTER,
            size=(300, -1)
        )
        self.search_ctrl.SetHint("Search...")
        self.search_ctrl.Bind(wx.EVT_TEXT, self.on_search)

        self.search_ctrl.Bind(wx.EVT_TEXT_ENTER, self.on_search)

        header_sizer.Add(self.search_ctrl, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 8)

        # -------- Right spacer --------
        header_sizer.AddStretchSpacer(1)

        # -------- Tenant Selector (RIGHT) --------
        tenants = self.load_tenants()

        if tenants:
            self.tenant_choice = wx.Choice(header_panel, choices=tenants)
            self.tenant_choice.SetSelection(0)
            self.tenant_choice.Bind(wx.EVT_CHOICE, self.on_tenant_change)
            self.apply_environment_color(tenants[0])

            header_sizer.Add(
                self.tenant_choice,
                0,
                wx.ALIGN_CENTER_VERTICAL | wx.RIGHT,
                12
            )
        else:
            add_btn = wx.Button(header_panel, label="+ Add Tenant")
            add_btn.Bind(wx.EVT_BUTTON, self.open_tenant_manager)

            header_sizer.Add(
                add_btn,
                0,
                wx.ALIGN_CENTER_VERTICAL | wx.RIGHT,
                12
            )

        header_panel.SetSizer(header_sizer)
        return header_panel

    def load_tenants(self):
        try:
            with open("environments.json", "r") as f:
                data = json.load(f)
            return list(data.get("SAC_TENANTS", {}).keys())
        except Exception:
            return []

    def get_active_tenant_color(self):
        """
        Returns wx.Colour based on Environment Color of a tenant
        """
        try:
            with open("environments.json", "r") as f:
                data = json.load(f)

            tenants = data.get("SAC_TENANTS", {})
            if not tenants:
                return None

            # If you later add active-tenant selection, change this logic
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
        active_tenant = None
        if hasattr(self, "tenant_choice"):
            active_tenant = self.tenant_choice.GetStringSelection()

        dlg = TenantManager(self, active_tenant=active_tenant)
        dlg.ShowModal()
        dlg.Destroy()
        # 🔥 Refresh tenant dropdown & UI after changes
        self.refresh_tenant_dropdown()

    def reset_environment_ui(self):
        default_bg = wx.SystemSettings.GetColour(wx.SYS_COLOUR_3DFACE)

        # Status bar
        if self.statusbar:
            self.statusbar.SetBackgroundColour(default_bg)
            self.statusbar.SetForegroundColour(wx.BLACK)
            self.statusbar.Refresh()

        # Menu panel (custom)
        if hasattr(self, "menu_panel"):
            self.menu_panel.SetBackgroundColour(default_bg)
            self.menu_panel.Refresh()

        # Tenant dropdown
        if hasattr(self, "tenant_choice"):
            self.tenant_choice.Clear()
            self.tenant_choice.Disable()

        # Clear search
        if hasattr(self, "search_ctrl"):
            self.search_ctrl.SetValue("")

        # Reset dashboard + menu
        if hasattr(self, "dashboard"):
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
            with open("environments.json", "r") as f:
                data = json.load(f)

            tenant = data.get("SAC_TENANTS", {}).get(tenant_name, {})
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

        # ---- Tenant dropdown ----
        if hasattr(self, "tenant_choice"):
            self.tenant_choice.SetBackgroundColour(color)
            self.tenant_choice.SetForegroundColour(wx.WHITE)
            self.tenant_choice.Refresh()

