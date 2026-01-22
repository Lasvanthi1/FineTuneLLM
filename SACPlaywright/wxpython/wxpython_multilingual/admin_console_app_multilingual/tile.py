import wx
import os
import sys
from theme import (
    AppTheme,
    apply_card_theme,
    apply_header_text,
    apply_body_text
)



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICONS_DIR = os.path.join(BASE_DIR, "assets", "icons")



class Tile(wx.Panel):
    """Reusable dashboard tile with favorite support"""

    def __init__(
        self,
        parent,
        header,
        description,
        on_click,
        is_favorite=False,
        on_favorite_toggle=None
    ):
        super().__init__(
            parent,
            size=(220, 120),
            style=wx.BORDER_SIMPLE | wx.CLIP_CHILDREN
        )

        self.header = header
        self.on_click = on_click
        self.on_favorite_toggle = on_favorite_toggle
        self.is_favorite = is_favorite
        self.description = description
        self.SetBackgroundColour(wx.Colour(245, 245, 245))
        self.SetMinSize((220, 120))
        self.SetCursor(wx.Cursor(wx.CURSOR_HAND))

        # ---------------- ROOT SIZER ----------------
        root = wx.BoxSizer(wx.VERTICAL)

        # ---------------- TOP ROW ----------------
        top = wx.BoxSizer(wx.HORIZONTAL)

        title = wx.StaticText(self, label=header)
        title.SetFont(
            wx.Font(
                10,
                wx.FONTFAMILY_DEFAULT,
                wx.FONTSTYLE_NORMAL,
                wx.FONTWEIGHT_BOLD
            )
        )

        top.Add(title, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 6)
        top.AddStretchSpacer()

        heart_off_path = os.path.join(ICONS_DIR, "heart_outline.png")
        heart_on_path = os.path.join(ICONS_DIR, "heart_filled.png")

        if not os.path.exists(heart_off_path):
            raise FileNotFoundError(f"Missing icon: {heart_off_path}")

        if not os.path.exists(heart_on_path):
            raise FileNotFoundError(f"Missing icon: {heart_on_path}")

        img_off = wx.Image(heart_off_path, wx.BITMAP_TYPE_PNG)
        img_on = wx.Image(heart_on_path, wx.BITMAP_TYPE_PNG)


        # Optional but recommended: enforce size
        img_off = img_off.Scale(16, 16, wx.IMAGE_QUALITY_HIGH)
        img_on = img_on.Scale(16, 16, wx.IMAGE_QUALITY_HIGH)

        self.bmp_off = wx.Bitmap(img_off)
        self.bmp_on = wx.Bitmap(img_on)


        self.heart = wx.StaticBitmap(
            self,
            bitmap=self.bmp_on if is_favorite else self.bmp_off
        )
        self.heart.SetCursor(wx.Cursor(wx.CURSOR_HAND))
        self.heart.SetMinSize((18, 18))

        top.Add(self.heart, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 6)

        # ---------------- DESCRIPTION ----------------
        desc = wx.StaticText(self, label=description)
        desc.Wrap(200)

        root.Add(top, 0, wx.EXPAND)
        root.Add(desc, 1, wx.LEFT | wx.RIGHT | wx.BOTTOM, 6)

        self.SetSizer(root)

        # ---------------- EVENTS ----------------
        self.Bind(wx.EVT_LEFT_UP, self._on_tile_click)
        title.Bind(wx.EVT_LEFT_UP, self._on_tile_click)
        desc.Bind(wx.EVT_LEFT_UP, self._on_tile_click)
        self.heart.Bind(wx.EVT_LEFT_UP, self._on_heart_click)

        # ---------------- THEME ----------------
        apply_card_theme(self)
        apply_header_text(title)
        apply_body_text(desc)

    # ------------------------------------------------
    # HEART CLICK (NO PROPAGATION)
    # ------------------------------------------------
    def _on_heart_click(self, event):
        self.is_favorite = not self.is_favorite

        self.heart.SetBitmap(
            self.bmp_on if self.is_favorite else self.bmp_off
        )

        if callable(self.on_favorite_toggle):
            self.on_favorite_toggle(self.header, self.is_favorite)

        event.StopPropagation()  # 🔑 CRITICAL

    # ------------------------------------------------
    # TILE CLICK
    # ------------------------------------------------
    def _on_tile_click(self, event):
        if callable(self.on_click):
            self.on_click()
