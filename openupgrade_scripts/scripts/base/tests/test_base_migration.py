# Copyright 2026 André de Kock
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests import TransactionCase

from odoo.addons.openupgrade_framework import openupgrade_test


@openupgrade_test
class TestBaseMigration(TransactionCase):
    def _child(self, key):
        action = self.env.ref(f"base.ou_object_lines_{key}")
        self.assertEqual(action.state, "multi")
        self.assertEqual(len(action.child_ids), 1)
        self.assertEqual(action.child_ids.state, "object_write")
        return action.child_ids

    def _run(self, key):
        partner = self.env["res.partner"].create({"name": f"OU object lines {key}"})
        self.env.ref(f"base.ou_object_lines_{key}").with_context(
            active_model="res.partner", active_id=partner.id, active_ids=partner.ids
        ).run()
        return partner

    def test_object_lines_many2one(self):
        admin = self.env.ref("base.user_admin")
        for key in ("m2o", "m2o_reference"):
            child = self._child(key)
            self.assertEqual(child.evaluation_type, "value")
            self.assertEqual(child.value, str(admin.id))
            self.assertEqual(child.resource_ref, admin)
            self.assertEqual(self._run(key).user_id, admin)

    def test_object_lines_many2many(self):
        tag = self.env.ref("base.ou_object_lines_tag")
        child = self._child("m2m")
        self.assertEqual(child.value, str(tag.id))
        self.assertEqual(child.update_m2m_operation, "add")
        self.assertIn(tag, self._run("m2m").category_id)

    def test_object_lines_selection(self):
        child = self._child("selection")
        self.assertEqual(child.value, "invoice")
        self.assertEqual(child.selection_value.value, "invoice")
        self.assertEqual(self._run("selection").type, "invoice")

    def test_object_lines_char(self):
        self.assertEqual(self._child("char").value, "OU-REF-17")
        self.assertEqual(self._run("char").ref, "OU-REF-17")

    def test_object_lines_integer(self):
        self.assertEqual(self._child("integer").value, "5")
        self.assertEqual(self._run("integer").color, 5)

    def test_object_lines_boolean(self):
        self.assertEqual(self._child("boolean_true").update_boolean_value, "true")
        self.assertEqual(self._child("boolean_false").update_boolean_value, "false")
        self.assertTrue(self._run("boolean_true").is_company)
        self.assertFalse(self._run("boolean_false").is_company)

    def test_object_lines_equation(self):
        child = self._child("equation")
        self.assertEqual(child.evaluation_type, "equation")
        self.assertEqual(child.value, "'OU-' + record.name")
        partner = self._run("equation")
        self.assertEqual(partner.ref, f"OU-{partner.name}")
