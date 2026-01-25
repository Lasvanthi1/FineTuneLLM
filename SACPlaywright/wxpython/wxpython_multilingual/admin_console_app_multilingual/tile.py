import wx
import os
import sys
from theme import apply_card_theme, apply_header_text, apply_body_text



def resource_path(*parts):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)

heart_off_path = resource_path("assets", "icons", "heart_outline.png")
heart_on_path  = resource_path("assets", "icons", "heart_filled.png")


class Tile(wx.Panel):
    def __init__(
        self,
        parent,
        header,
        description,
        on_click,
        is_favorite=False,
        on_favorite_toggle=None
    ):
        super().__init__(parent, size=(220, 120), style=wx.BORDER_SIMPLE)

        self.header = header
        self.description = description
        self.on_click = on_click
        self.on_favorite_toggle = on_favorite_toggle
        self.is_favorite = is_favorite

        self.SetCursor(wx.Cursor(wx.CURSOR_HAND))

        # ---------------- HEART ICONS (CRITICAL FIX) ----------------
        heart_off_path = resource_path("assets", "icons", "heart_outline.png")
        heart_on_path  = resource_path("assets", "icons", "heart_filled.png")

        if not os.path.exists(heart_off_path) or not os.path.exists(heart_on_path):
            raise FileNotFoundError("Heart icon PNGs not found")

        img_off = wx.Image(heart_off_path, wx.BITMAP_TYPE_PNG)
        img_on  = wx.Image(heart_on_path,  wx.BITMAP_TYPE_PNG)

        # 🔑 FORCE SIZE (THIS IS WHAT FIXES THE SQUARE)
        img_off = img_off.Rescale(18, 18, wx.IMAGE_QUALITY_HIGH)
        img_on  = img_on.Rescale(18, 18, wx.IMAGE_QUALITY_HIGH)

        self.bmp_off = wx.Bitmap(img_off)
        self.bmp_on  = wx.Bitmap(img_on)

        # ---------------- LAYOUT ----------------
        root = wx.BoxSizer(wx.VERTICAL)
        top = wx.BoxSizer(wx.HORIZONTAL)

        title_lbl = wx.StaticText(self, label=header)
        title_lbl.Wrap(180)

        self.heart = wx.StaticBitmap(
            self,
            bitmap=self.bmp_on if is_favorite else self.bmp_off
        )

        # 🔑 DO NOT ALLOW THEME PAINT HERE
        self.heart.SetBackgroundStyle(wx.BG_STYLE_ERASE)
        self.heart.SetSize(self.bmp_off.GetSize())
        self.heart.SetMinSize(self.bmp_off.GetSize())
        self.heart.SetCursor(wx.Cursor(wx.CURSOR_HAND))

        top.Add(title_lbl, 1, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 6)
        top.Add(self.heart, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 6)

        desc_lbl = wx.StaticText(self, label=description)
        desc_lbl.Wrap(200)

        root.Add(top, 0, wx.EXPAND)
        root.Add(desc_lbl, 1, wx.LEFT | wx.RIGHT | wx.BOTTOM, 6)

        self.SetSizer(root)

        # ---------------- EVENTS ----------------
        self.Bind(wx.EVT_LEFT_UP, self._on_tile_click)
        title_lbl.Bind(wx.EVT_LEFT_UP, self._on_tile_click)
        desc_lbl.Bind(wx.EVT_LEFT_UP, self._on_tile_click)
        self.heart.Bind(wx.EVT_LEFT_UP, self._on_heart_click)

        # ---------------- THEME ----------------
        apply_card_theme(self)
        apply_header_text(title_lbl)
        apply_body_text(desc_lbl)

    # -------------------------------------------------
    def set_favorite(self, is_favorite):
        self.is_favorite = bool(is_favorite)
        self.heart.SetBitmap(self.bmp_on if self.is_favorite else self.bmp_off)
        self.heart.Refresh()

    # -------------------------------------------------
    def _on_heart_click(self, event):
        self.is_favorite = not self.is_favorite
        self.heart.SetBitmap(self.bmp_on if self.is_favorite else self.bmp_off)
        self.heart.Refresh()

        if callable(self.on_favorite_toggle):
            self.on_favorite_toggle(self.header, self.is_favorite)

        event.StopPropagation()

    # -------------------------------------------------
    def _on_tile_click(self, event):
        if callable(self.on_click):
            self.on_click()
