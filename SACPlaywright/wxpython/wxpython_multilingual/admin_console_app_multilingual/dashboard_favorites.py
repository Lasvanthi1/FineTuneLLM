import wx
from tile import Tile


class DashboardFavorites:
    def __init__(self, parent, on_favorite_toggle):
        self.parent = parent
        self.on_favorite_toggle = on_favorite_toggle
        self.favorite_titles = set()
        self.tiles = {}

        # ===== Favorites Header =====
        self.header = wx.StaticText(parent, label="Favorites")
        self.header.SetFont(wx.Font(
            12, wx.FONTFAMILY_SWISS,
            wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD
        ))

        # ===== Favorites Container =====
        self.sizer = wx.WrapSizer(wx.HORIZONTAL)

        parent.main_sizer.Add(self.header, 0, wx.ALL, 10)
        parent.main_sizer.Add(self.sizer, 0, wx.EXPAND | wx.LEFT, 10)

        self.header.Hide()

    # ------------------------------
    def add_favorite(self, tile_data):
        tile_id = tile_data["id"]

        if tile_id in self.tiles:
            return

        tile = Tile(
            self.parent,
            title=tile_data["title"],
            description=tile_data["description"],
            icon=tile_data["icon"],
            on_click=tile_data["on_click"],
            is_favorite=True,
            tile_id=tile_id,
            on_favorite_toggle=self.on_favorite_toggle
        )

        self.tiles[tile_id] = tile
        self.sizer.Add(tile, 0, wx.ALL, 6)

        self.header.Show()
        self.parent.Layout()
        self.parent.SetupScrolling()

    # ------------------------------
    def remove_favorite(self, tile_id):
        tile = self.tiles.pop(tile_id, None)
        if not tile:
            return

        tile.Destroy()

        if not self.tiles:
            self.header.Hide()

        self.parent.Layout()
        self.parent.SetupScrolling()

    # ------------------------------
    def has_favorites(self):
        return bool(self.tiles)

    def toggle(self, title, is_favorite):
        if is_favorite:
            self.add(title)
        else:
            self.remove(title)

    def toggle(self, tile,is_favorite):
        title = tile.title

        if title in self.favorite_titles:
            self.favorite_titles.remove(title)
            self.remove_favorite_tile(title)
        else:
            self.favorite_titles.add(title)
            self.add_favorite_tile(tile)

    def add_favorite_tile(self, tile):
        fav_tile = tile.clone_for_favorite(self)
        self.sizer.Add(fav_tile, 0, wx.EXPAND | wx.ALL, 5)
        self.Layout()

    def remove_favorite_tile(self, title):
        for child in self.GetChildren():
            if getattr(child, "title", None) == title:
                self.sizer.Detach(child)
                child.Destroy()
                break
        self.Layout()

