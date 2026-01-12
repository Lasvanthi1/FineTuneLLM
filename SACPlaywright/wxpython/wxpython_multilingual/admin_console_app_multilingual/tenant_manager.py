import wx
import json
import os
from environment import EnvDialog
from locale_manager import LocaleManager


JSON_FILE = "environments.json"
_ = wx.GetTranslation

class TenantManager(wx.Dialog):
    def __init__(self, parent):
        super().__init__(parent, title=_("Manage SAC Tenants"), size=(400, 300))

        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        self.listbox = wx.ListBox(panel)
        vbox.Add(self.listbox, 1, wx.EXPAND | wx.ALL, 10)

        btns = wx.BoxSizer(wx.HORIZONTAL)
        add_btn = wx.Button(panel, label=_("Add"))
        edit_btn = wx.Button(panel, label=_("Edit"))
        del_btn = wx.Button(panel, label=_("Delete"))
        rename_btn = wx.Button(panel, label=_("Rename"))

        btns.Add(add_btn)
        btns.Add(edit_btn)
        btns.Add(del_btn)
        btns.Add(rename_btn)#, 0, wx.ALL, 5)


        vbox.Add(btns, 0, wx.ALIGN_CENTER | wx.BOTTOM, 10)

        panel.SetSizer(vbox)

        add_btn.Bind(wx.EVT_BUTTON, self.add_tenant)
        edit_btn.Bind(wx.EVT_BUTTON, self.edit_tenant)
        del_btn.Bind(wx.EVT_BUTTON, self.delete_tenant)
        rename_btn.Bind(wx.EVT_BUTTON, self.rename_tenant)

        self.listbox.Bind(wx.EVT_LISTBOX_DCLICK, self.edit_tenant)

        self.load_tenants()

    def load_tenants(self):
        self.listbox.Clear()
        if not os.path.exists(JSON_FILE):
            return
        with open(JSON_FILE) as f:
            tenants = json.load(f).get(_("SAC_TENANTS"), {})
        self.listbox.AppendItems(list(tenants.keys()))

    def add_tenant(self, event):
        dlg = wx.TextEntryDialog(self, _("Tenant name:"))
        if dlg.ShowModal() == wx.ID_OK:
            EnvDialog(self, dlg.GetValue()).ShowModal()
            self.load_tenants()
        dlg.Destroy()

    def edit_tenant(self, event):
        sel = self.listbox.GetSelection()
        if sel == wx.NOT_FOUND:
            return
        EnvDialog(self, self.listbox.GetString(sel)).ShowModal()
        self.load_tenants()

    def delete_tenant(self, event):
        sel = self.listbox.GetSelection()
        if sel == wx.NOT_FOUND:
            return
        name = self.listbox.GetString(sel)

        with open(JSON_FILE) as f:
            data = json.load(f)
        data.get(_("SAC_TENANTS"), {}).pop(name, None)

        with open(JSON_FILE, "w") as f:
            json.dump(data, f, indent=4)

        self.load_tenants()

    def rename_tenant(self, event):
        sel = self.listbox.GetSelection()
        if sel == wx.NOT_FOUND:
            wx.MessageBox(_("Select a tenant to rename"), _("Error"))
            return

        old_name = self.listbox.GetString(sel)

        dlg = wx.TextEntryDialog(
            self,
            _("Enter new tenant name:"),
            _("Rename Tenant"),
            value=old_name
        )

        if dlg.ShowModal() != wx.ID_OK:
            dlg.Destroy()
            return

        new_name = dlg.GetValue().strip()
        dlg.Destroy()

        if not new_name or new_name == old_name:
            return

        # Load JSON
        if not os.path.exists(JSON_FILE):
            return

        with open(JSON_FILE, "r") as f:
            data = json.load(f)

        tenants = data.get("SAC_TENANTS", {})

        if new_name in tenants:
            wx.MessageBox(_("Tenant name already exists"), _("Error"))
            return

        # Rename operation
        tenants[new_name] = tenants.pop(old_name)

        with open(JSON_FILE, "w") as f:
            json.dump(data, f, indent=4)

        self.load_tenants()

