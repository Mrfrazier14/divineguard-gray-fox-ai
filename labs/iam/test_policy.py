import unittest

from policy import Principal, Resource, can_access


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.draft = Resource("sandbox-a")

    def principal(self, *roles, tenant="sandbox-a", user="demo-user"):
        return Principal(user, tenant, frozenset(roles))

    def test_anonymous_denied(self):
        self.assertFalse(can_access(None, self.draft, "read_draft"))

    def test_viewer_can_read(self):
        self.assertTrue(can_access(self.principal("viewer"), self.draft, "read_draft"))

    def test_viewer_not_editor(self):
        self.assertFalse(can_access(self.principal("viewer"), self.draft, "edit_draft"))

    def test_editor_can_edit(self):
        self.assertTrue(can_access(self.principal("editor"), self.draft, "edit_draft"))

    def test_editor_not_admin(self):
        self.assertFalse(can_access(self.principal("editor"), self.draft, "manage_members"))

    def test_admin_can_manage_members(self):
        self.assertTrue(can_access(self.principal("admin"), self.draft, "manage_members"))

    def test_cross_tenant_admin_denied(self):
        self.assertFalse(can_access(self.principal("admin", tenant="sandbox-b"), self.draft, "manage_members"))

    def test_unknown_role_denied(self):
        self.assertFalse(can_access(self.principal("superuser"), self.draft, "read_draft"))

    def test_unknown_action_denied(self):
        self.assertFalse(can_access(self.principal("admin"), self.draft, "delete_all"))

    def test_empty_roles_denied(self):
        self.assertFalse(can_access(self.principal(), self.draft, "read_draft"))

    def test_multiple_roles_union(self):
        self.assertTrue(can_access(self.principal("viewer", "editor"), self.draft, "edit_draft"))

    def test_missing_user_denied(self):
        self.assertFalse(can_access(self.principal("admin", user=""), self.draft, "read_draft"))

    def test_missing_tenant_denied_even_when_equal(self):
        self.assertFalse(can_access(self.principal("admin", tenant=""), Resource(""), "read_draft"))

    def test_non_string_action_denied(self):
        self.assertFalse(can_access(self.principal("admin"), self.draft, ["read_draft"]))


if __name__ == "__main__":
    unittest.main()
