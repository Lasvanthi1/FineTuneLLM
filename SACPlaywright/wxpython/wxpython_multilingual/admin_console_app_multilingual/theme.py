# theme.py
import wx


class AppTheme:
    """
    Centralized theme definition.
    Fonts are created lazily to avoid wx.App initialization errors.
    """

    # ===== COLORS (SAFE AT IMPORT TIME) =====
    BG_APP = wx.Colour(245, 247, 250)
    BG_PANEL = wx.Colour(255, 255, 255)
    BG_HEADER = wx.Colour(240, 242, 245)
    BG_HOVER = wx.Colour(235, 238, 243)

    PRIMARY = wx.Colour(30, 136, 229)
    ACCENT = wx.Colour(220, 53, 69)

    TEXT_PRIMARY = wx.Colour(33, 37, 41)
    TEXT_SECONDARY = wx.Colour(108, 117, 125)

    BORDER_LIGHT = wx.Colour(220, 224, 229)

    # ===== FONTS (LAZY INIT) =====
    _FONT_TITLE = None
    _FONT_BODY = None
    _FONT_SMALL = None

    @classmethod
    def font_title(cls):
        if cls._FONT_TITLE is None:
            cls._FONT_TITLE = wx.Font(
                11, wx.FONTFAMILY_SWISS,
                wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD
            )
        return cls._FONT_TITLE

    @classmethod
    def font_body(cls):
        if cls._FONT_BODY is None:
            cls._FONT_BODY = wx.Font(
                9, wx.FONTFAMILY_SWISS,
                wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL
            )
        return cls._FONT_BODY

    @classmethod
    def font_small(cls):
        if cls._FONT_SMALL is None:
            cls._FONT_SMALL = wx.Font(
                8, wx.FONTFAMILY_SWISS,
                wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL
            )
        return cls._FONT_SMALL


# ===== HELPERS =====

def apply_panel_theme(panel: wx.Window):
    panel.SetBackgroundColour(AppTheme.BG_APP)


def apply_card_theme(panel: wx.Window):
    panel.SetBackgroundColour(AppTheme.BG_PANEL)
    panel.SetForegroundColour(AppTheme.TEXT_PRIMARY)


def apply_header_text(label: wx.StaticText):
    label.SetFont(AppTheme.font_title())
    label.SetForegroundColour(AppTheme.TEXT_PRIMARY)


def apply_body_text(label: wx.StaticText):
    label.SetFont(AppTheme.font_body())
    label.SetForegroundColour(AppTheme.TEXT_SECONDARY)
