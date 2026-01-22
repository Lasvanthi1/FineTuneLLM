import wx
from tile import Tile
from theme import (
    AppTheme,
    apply_panel_theme,
    apply_header_text
)



class Dashboard(wx.ScrolledWindow):

    def __init__(self, parent):
        super().__init__(parent, style=wx.VSCROLL)

        self.SetScrollRate(10, 10)

        # --------------------------------------------------
        # DATA
        # --------------------------------------------------
        self.categories = {
            "User Management": [
                ("Create Users", "Bulk create users",
                 lambda: self.action("Bulk User Create")),
                ("Update Users", "Bulk update users",
                 lambda: self.action("Bulk User Update")),
                ("Delete Users", "Bulk delete users",
                 lambda: self.action("Bulk User Delete")),
                ("Deactivate Users", "Deactivate users",
                 lambda: self.action("Bulk User Deactivate")),
                ("User Roles", "Manage user roles",
                 lambda: self.action("User Roles")),
            ],

            "Teams Management": [
                ("Create Team", "Create a new team",
                 lambda: self.action("Create Team")),
                ("Manage Teams", "Edit existing teams",
                 lambda: self.action("Manage Teams")),
                ("Team Permissions", "Configure permissions",
                 lambda: self.action("Team Permissions")),
                ("Team Members", "Manage team members",
                 lambda: self.action("Team Members")),
                ("Import Teams", "Bulk import teams",
                 lambda: self.action("Import Teams")),
            ],

            "Content Management": [
                ("Upload Content", "Upload new content",
                 lambda: self.action("Upload Content")),
                ("Manage Content", "Edit existing content",
                 lambda: self.action("Manage Content")),
                ("Content Approval", "Approve or reject content",
                 lambda: self.action("Content Approval")),
                ("Archive Content", "Archive unused content",
                 lambda: self.action("Archive Content")),
                ("Content Metadata", "Edit content metadata",
                 lambda: self.action("Content Metadata")),
            ],

            "Settings": [
                ("General Settings", "Configure application settings",
                 lambda: self.action("General Settings")),
                ("Security", "Security and access control",
                 lambda: self.action("Security")),
                ("Integrations", "External system integrations",
                 lambda: self.action("Integrations")),
                ("Manage SAC Tenants", "Tenant configuration",
                 self.open_tenants),
                ("Language", "Change application language",
                 lambda: self.action("Language")),
            ],
        }

        # --------------------------------------------------
        # STATE
        # --------------------------------------------------
        self.favorite_titles = set()
        self.tile_by_title = {}

        self.category_headers = {}
        self.category_tiles = {}

        # --------------------------------------------------
        # ROOT SIZER
        # --------------------------------------------------
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)

        # --------------------------------------------------
        # FAVORITES SECTION
        # --------------------------------------------------
        self.fav_header = wx.StaticText(self, label="Favorites")
        self.fav_header.SetFont(
            wx.Font(11, wx.FONTFAMILY_DEFAULT,
                    wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        )
        self.fav_header.Hide()

        self.fav_panel = wx.Panel(self)
        self.fav_sizer = wx.WrapSizer()
        self.fav_panel.SetSizer(self.fav_sizer)
        self.fav_panel.Hide()

        self.main_sizer.Add(self.fav_header, 0, wx.ALL, 12)
        self.main_sizer.Add(self.fav_panel, 0, wx.LEFT, 10)

        # --------------------------------------------------
        # BUILD DASHBOARD
        # --------------------------------------------------
        for category, tile_defs in self.categories.items():

            header = wx.StaticText(self, label=category)
            header.SetFont(
                wx.Font(11, wx.FONTFAMILY_DEFAULT,
                        wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
            )
            self.main_sizer.Add(header, 0, wx.ALL, 12)
            self.category_headers[category] = header

            grid = wx.WrapSizer()
            self.category_tiles[category] = []

            for title, desc, callback in tile_defs:
                tile = Tile(
                    self,
                    title,
                    desc,
                    callback,
                    is_favorite=title in self.favorite_titles,
                    on_favorite_toggle=self.on_favorite_toggle
                )

                grid.Add(tile, 0, wx.ALL, 6)

                self.category_tiles[category].append(
                    (tile, title.lower(), desc.lower())
                )

                # 🔑 Register original tile
                self.tile_by_title[title] = tile

            self.main_sizer.Add(grid, 0, wx.LEFT, 10)

        # --------------------------------------------------
        # NO RESULTS LABEL
        # --------------------------------------------------
        self.no_results = wx.StaticText(
            self,
            label="No results found",
            style=wx.ALIGN_CENTER
        )
        self.no_results.SetFont(
            wx.Font(11, wx.FONTFAMILY_DEFAULT,
                    wx.FONTSTYLE_ITALIC, wx.FONTWEIGHT_NORMAL)
        )
        self.no_results.SetForegroundColour(wx.Colour(120, 120, 120))
        self.no_results.Hide()

        self.main_sizer.AddStretchSpacer()
        self.main_sizer.Add(self.no_results, 0, wx.ALIGN_CENTER | wx.ALL, 20)

        self.SetSizer(self.main_sizer)
        self.FitInside()

        apply_panel_theme(self)

        # Initial favorites render
        self.rebuild_favorites()

    # --------------------------------------------------
    # FAVORITE TOGGLE (SYNC FIX)
    # --------------------------------------------------
    def on_favorite_toggle(self, title, is_favorite):

        if is_favorite:
            self.favorite_titles.add(title)
        else:
            self.favorite_titles.discard(title)

        # 🔑 Sync original tile state
        original = self.tile_by_title.get(title)
        if original:
            original.is_favorite = is_favorite
            original.heart.SetBitmap(
                original.bmp_on if is_favorite else original.bmp_off
            )

        self.rebuild_favorites()

    # --------------------------------------------------
    # FAVORITES REBUILD
    # --------------------------------------------------
    def rebuild_favorites(self):

        self.fav_sizer.Clear(delete_windows=True)

        if not self.favorite_titles:
            self.fav_header.Hide()
            self.fav_panel.Hide()
            self.Layout()
            self.FitInside()
            return

        self.fav_header.Show()
        self.fav_panel.Show()

        for category, tiles in self.category_tiles.items():
            for tile, title_lc, desc_lc in tiles:
                if tile.header in self.favorite_titles:
                    fav_tile = Tile(
                        self.fav_panel,
                        tile.header,
                        tile.description,
                        tile.on_click,
                        is_favorite=True,
                        on_favorite_toggle=self.on_favorite_toggle
                    )

                    self.fav_sizer.Add(fav_tile, 0, wx.ALL, 6)

        self.fav_panel.Layout()
        self.Layout()
        self.FitInside()

    # --------------------------------------------------
    # SEARCH SUPPORT (ALREADY WORKING)
    # --------------------------------------------------
    def filter_tiles(self, query):
        query = query.lower().strip()
        found = False

        for category, tiles in self.category_tiles.items():
            visible_in_category = False

            for tile, title_lc, desc_lc in tiles:
                match = query in title_lc or query in desc_lc
                tile.Show(match)
                visible_in_category |= match

            self.category_headers[category].Show(visible_in_category)
            found |= visible_in_category

        self.no_results.Show(not found)
        self.Layout()
        self.FitInside()



    def on_tenant_changed(self):
        """
        Called from frame.py when tenant selection changes.
        Resets filters and rebuilds favorites safely.
        """
        # Clear search filter
        self.filter_tiles("")

        # Rebuild favorites section
        self.rebuild_favorites()

    # --------------------------------------------------
    # PLACEHOLDERS (UNCHANGED)
    # --------------------------------------------------
    def action(self, name):
        wx.MessageBox(f"Action: {name}", "Info")

    def open_tenants(self):
        wx.MessageBox("Open tenant manager", "Info")

    def filter_items(self, query):
        self.filter_tiles(query)
