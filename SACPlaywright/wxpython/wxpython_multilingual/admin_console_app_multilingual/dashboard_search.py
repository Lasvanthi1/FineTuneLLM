#search logic
class DashboardSearch:
    def __init__(self, dashboard):
        self.dashboard = dashboard

    def apply(self, query):
        query = query.lower().strip()
        found = False

        for cat, items in self.dashboard.category_tiles.items():
            visible_cat = False
            for tile, title, desc in items:
                match = query in title or query in desc
                tile.Show(match or not query)
                visible_cat |= match

            self.dashboard.category_headers[cat].Show(
                visible_cat or not query
            )
            found |= visible_cat

        self.dashboard.no_results.Show(not found and bool(query))
        self.dashboard.Layout()
