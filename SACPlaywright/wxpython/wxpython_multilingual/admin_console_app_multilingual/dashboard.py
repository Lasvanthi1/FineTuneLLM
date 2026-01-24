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

        self.category_headers = {}
        self.category_tiles = {}

        self.search = DashboardSearch(self)

        self.categories = build_categories(self)
        self.favorites = DashboardFavorites(
            self,
            on_favorite_toggle=self.on_favorite_toggle
        )
        self.main_sizer.Add(self.favorites, 0, wx.EXPAND | wx.ALL, 5)
        self.favorites.Hide()

        build_tiles(self)

        self.no_results = wx.StaticText(
            self, label="No results found",
            style=wx.ALIGN_CENTER
        )
        self.no_results.Hide()

        self.main_sizer.AddStretchSpacer()
        self.main_sizer.Add(self.no_results, 0, wx.ALL | wx.ALIGN_CENTER, 20)

        self.FitInside()

    def action(self, name):
        self.GetParent().GetParent().show_action_popup(name)

    def open_tenants(self):
        frame = self.GetParent().GetParent()
        frame.open_manage_tenant_dialog()

    def rebuild_favorites(self):
        self.Layout()

    def filter_tiles(self, query):
        self.search.apply(query)

    def on_tenant_changed(self):
        self.favorites.clear()
        self.filter_tiles("")

    def filter_items(self, query):
        self.filter_tiles(query)

    def on_favorite_toggle(self, tile_id, is_favorite):
        tile_data = self.tile_registry[tile_id]

        if is_favorite:
            self.favourites.add_favorite(tile_data)
        else:
            self.favourites.remove_favorite(tile_id)

    def clear(self):
        self.favorite_titles.clear()

        for child in self.GetChildren():
            self.sizer.Detach(child)
            child.Destroy()

        self.Layout()
