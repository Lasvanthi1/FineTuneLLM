import wx
import os

class LocaleManager:
    def __init__(self):
        self.locale = None

    def set_language(self, code):
        if self.locale:
            del self.locale

        self.locale = wx.Locale()
        #lang map
        lang_map = {
            "en": wx.LANGUAGE_ENGLISH,
            "fr": wx.LANGUAGE_FRENCH,
            "es": wx.LANGUAGE_SPANISH
        }

        self.locale.Init(lang_map.get(code, wx.LANGUAGE_ENGLISH))

        base = os.path.join(os.path.dirname(__file__), "locale")
        self.locale.AddCatalogLookupPathPrefix(base)
        self.locale.AddCatalog("app")
