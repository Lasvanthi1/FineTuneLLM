# dashboard.py
import wx

from dashboard_data import build_categories
from dashboard_favorites import DashboardFavorites
from dashboard_search import DashboardSearch
from dashboard_builder import build_tiles


class Dashboard(wx.ScrolledWindow):
    def __init__(self, parent):
        super().__init__(parent, style=wx.VSCROLL)
        self.SetScrollRate(10, 10)

        self.main_sizer = wx.BoxSizer(wx.VERTICAL)
        self.SetSizer(self.main_sizer)

        self.header_font = wx.Font(
            11, wx.FONTFAMILY_DEFAULT,
            wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD
        )

        # Storage for search + sync
        self.category_headers = {}
        self.category_tiles = {}
        self.all_tiles = []
        self.tile_info = {}     # title -> (desc, callback)
        self.tile_registry = {} # title -> dict used by favorites

        self.search = DashboardSearch(self)
        self.categories = build_categories(self)

        # Favorites section (top) - create ONCE
        self.favorites = DashboardFavorites(
            self,
            on_favorite_toggle=self.on_favorite_toggle
        )
        self.main_sizer.Add(self.favorites, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 5)

        # Build main tiles
        build_tiles(self)

        # No results panel
        self.no_results = wx.StaticText(
            self,
            label="No results found",
            style=wx.ALIGN_CENTER
        )
        self.no_results.Hide()

        self.main_sizer.AddStretchSpacer()
        self.main_sizer.Add(self.no_results, 0, wx.ALL | wx.ALIGN_CENTER, 20)

        self.FitInside()

    # ------------------------------
    # Actions / navigation
    # ------------------------------
    def action(self, name):
        self.GetParent().GetParent().show_action_popup(name)

    def open_tenants(self):
        frame = self.GetParent().GetParent()
        frame.open_manage_tenant_dialog()

    # ------------------------------
    # Search API used by frame.py
    # ------------------------------
    def filter_tiles(self, query):
        self.search.apply(query)

    def filter_items(self, query):
        self.filter_tiles(query)

    # ------------------------------
    # Tenant API used by frame.py
    # ------------------------------
    def on_tenant_changed(self, tenant_name=None):
        if tenant_name:
            self.favorites.load_for_tenant(tenant_name)
        else:
            self.favorites.clear()

        self.filter_tiles("")

    # ------------------------------
    # Favorites callback used by Tile
    # ------------------------------
    def on_favorite_toggle(self, title, is_favorite):
        self.favorites.toggle(title, is_favorite)

    def notify_tenant_change_from_dashboard(self, tenant_name: str):
        """
        Called when tenant is changed via dashboard icon bar (not frame dropdown).
        Keeps UI color in sync without changing existing logic.
        """
        frame = self.GetParent().GetParent()  # Dashboard -> panel -> AdminFrame

        # keep frame's active tenant consistent
        frame.active_tenant = tenant_name

        # update frame-level UI colors (status bar etc.)
        if hasattr(frame, "apply_environment_color"):
            frame.apply_environment_color(tenant_name)

        # existing dashboard refresh logic
        self.on_tenant_changed(tenant_name)
