# dashboard_favorites.py
import wx

from tile import Tile
from environment import get_favorites, set_favorites


class DashboardFavorites(wx.Panel):
    """
    Favorites area shown at the top of the dashboard.
    - Stores favorites per tenant in environments.json
    - Tile calls: on_favorite_toggle(title, is_favorite)
    """

    def __init__(self, dashboard, on_favorite_toggle=None):
        super().__init__(dashboard)
        self.dashboard = dashboard
        self.on_favorite_toggle = on_favorite_toggle  # accepted for compatibility

        self.tenant_name = None
        self.favorite_titles = set()
        self.tiles_by_title = {}

        root = wx.BoxSizer(wx.VERTICAL)

        self.header = wx.StaticText(self, label="Favorites")
        self.header.SetFont(wx.Font(
            12, wx.FONTFAMILY_SWISS,
            wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD
        ))

        self.wrap = wx.WrapSizer(wx.HORIZONTAL)

        root.Add(self.header, 0, wx.ALL, 10)
        root.Add(self.wrap, 0, wx.EXPAND | wx.LEFT, 10)

        self.SetSizer(root)
        self.header.Hide()

    # ----------------------------
    def clear(self):
        """Remove all favorite tiles UI and reset state."""
        for t in list(self.tiles_by_title.values()):
            self.wrap.Detach(t)
            t.Destroy()
        self.tiles_by_title.clear()

        self.favorite_titles.clear()
        self.tenant_name = None

        self.header.Hide()
        self.dashboard.Layout()
        self.dashboard.FitInside()

    # ----------------------------
    def load_for_tenant(self, tenant_name: str):
        """Load favorites for tenant and rebuild UI + sync hearts."""
        self.tenant_name = tenant_name
        favs = get_favorites(tenant_name) if tenant_name else []
        self.favorite_titles = set(favs)

        # Clear only UI tiles (keep favorite_titles already loaded)
        for t in list(self.tiles_by_title.values()):
            self.wrap.Detach(t)
            t.Destroy()
        self.tiles_by_title.clear()

        if not self.favorite_titles:
            self.header.Hide()
        else:
            self.header.Show()

        for title in favs:
            self._add_favorite_tile_ui(title)

        self._sync_main_tiles()

    # ----------------------------
    def toggle(self, title: str, is_favorite: bool):
        """Called by Tile heart click."""
        if not self.tenant_name:
            return

        if is_favorite:
            self.favorite_titles.add(title)
            self._add_favorite_tile_ui(title)
        else:
            self.favorite_titles.discard(title)
            self._remove_favorite_tile_ui(title)

        set_favorites(self.tenant_name, sorted(self.favorite_titles))

        # Header visibility
        if self.favorite_titles:
            self.header.Show()
        else:
            self.header.Hide()

        self._sync_main_tiles()

    # ----------------------------
    def _add_favorite_tile_ui(self, title: str):
        if title in self.tiles_by_title:
            return

        data = getattr(self.dashboard, "tile_registry", {}).get(title)
        if not data:
            return

        tile = Tile(
            self,
            header=data["title"],
            description=data["description"],
            on_click=data["on_click"],
            is_favorite=True,
            on_favorite_toggle=self.toggle
        )

        self.tiles_by_title[title] = tile
        self.wrap.Add(tile, 0, wx.ALL, 6)

        self.dashboard.Layout()
        self.dashboard.FitInside()

    # ----------------------------
    def _remove_favorite_tile_ui(self, title: str):
        tile = self.tiles_by_title.pop(title, None)
        if not tile:
            return

        self.wrap.Detach(tile)
        tile.Destroy()

        self.dashboard.Layout()
        self.dashboard.FitInside()

    # ----------------------------
    def _sync_main_tiles(self):
        """Sync heart state on main dashboard tiles."""
        favs = self.favorite_titles

        for _cat, items in self.dashboard.category_tiles.items():
            for tile, _t, _d in items:
                tile.set_favorite(tile.header in favs)

        self.dashboard.Layout()
        self.dashboard.FitInside()
