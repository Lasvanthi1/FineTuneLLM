#tile data
def build_categories(dashboard):
    return {
        "User Management": [
            ("Create Users", "Bulk create users",
             lambda: dashboard.action("Bulk User Create")),
            ("Update Users", "Bulk update users",
             lambda: dashboard.action("Bulk User Update")),
            ("Delete Users", "Bulk delete users",
             lambda: dashboard.action("Bulk User Delete")),
            ("Deactivate Users", "Deactivate users",
             lambda: dashboard.action("Bulk User Deactivate")),
            ("User Roles", "Manage user roles",
             lambda: dashboard.action("User Roles")),
        ],

        "Teams Management": [
            ("Create Team", "Create a new team",
             lambda: dashboard.action("Create Team")),
            ("Manage Teams", "Edit existing teams",
             lambda: dashboard.action("Manage Teams")),
            ("Team Permissions", "Configure permissions",
             lambda: dashboard.action("Team Permissions")),
            ("Team Members", "Manage team members",
             lambda: dashboard.action("Team Members")),
            ("Import Teams", "Bulk import teams",
             lambda: dashboard.action("Import Teams")),
        ],

        "Content Management": [
            ("Upload Content", "Upload new content",
             lambda: dashboard.action("Upload Content")),
            ("Manage Content", "Edit existing content",
             lambda: dashboard.action("Manage Content")),
            ("Content Approval", "Approve or reject content",
             lambda: dashboard.action("Content Approval")),
            ("Archive Content", "Archive unused content",
             lambda: dashboard.action("Archive Content")),
            ("Content Metadata", "Edit content metadata",
             lambda: dashboard.action("Content Metadata")),
        ],

        "Settings": [
            ("General Settings", "Configure application settings",
             lambda: dashboard.action("General Settings")),
            ("Security", "Security and access control",
             lambda: dashboard.action("Security")),
            ("Integrations", "External system integrations",
             lambda: dashboard.action("Integrations")),
            ("Manage SAC Tenants", "Tenant configuration",
             dashboard.open_tenants),
        ],
    }
