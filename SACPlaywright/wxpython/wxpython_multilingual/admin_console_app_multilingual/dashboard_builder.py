# dashboard_builder.py
import wx
from tile import Tile


def build_tiles(dashboard):
    dashboard.tile_registry = {}

    for category, tile_defs in dashboard.categories.items():
        header = wx.StaticText(dashboard, label=category)
        header.SetFont(dashboard.header_font)
        dashboard.main_sizer.Add(header, 0, wx.ALL, 12)
        dashboard.category_headers[category] = header

        grid = wx.WrapSizer()
        dashboard.category_tiles[category] = []

        for title, desc, cb in tile_defs:
            # registry used by favorites
            dashboard.tile_registry[title] = {
                "title": title,
                "description": desc,
                "on_click": cb
            }

            tile = Tile(
                dashboard,
                header=title,
                description=desc,
                on_click=cb,
                is_favorite=(title in dashboard.favorites.favorite_titles),
                on_favorite_toggle=dashboard.favorites.toggle
            )

            grid.Add(tile, 0, wx.ALL, 6)
            dashboard.category_tiles[category].append(
                (tile, title.lower(), desc.lower())
            )

        dashboard.main_sizer.Add(grid, 0, wx.LEFT, 10)
