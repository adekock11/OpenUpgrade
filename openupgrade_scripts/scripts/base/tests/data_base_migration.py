# Copyright 2026 André de Kock
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

env = locals().get("env")

# Server actions of type "Update the Record" with one value line per field type.
# In 17.0 each line becomes a child "Update Record" action, which must keep the
# value that the line wrote in 16.0.
partner_model = env["ir.model"]._get("res.partner")
admin = env.ref("base.user_admin")
tag = env["res.partner.category"].create({"name": "OU object lines tag"})


def field(name):
    return env["ir.model.fields"]._get("res.partner", name)


cases = {
    "m2o": (field("user_id"), str(admin.id), "value"),
    "m2o_reference": (field("user_id"), str(admin.id), "reference"),
    "m2m": (field("category_id"), str(tag.id), "value"),
    "selection": (field("type"), "invoice", "value"),
    "char": (field("ref"), "OU-REF-17", "value"),
    "integer": (field("color"), "5", "value"),
    "boolean_true": (field("is_company"), "True", "value"),
    "boolean_false": (field("is_company"), "False", "value"),
    "equation": (field("ref"), "'OU-' + record.name", "equation"),
}
for key, (fld, value, evaluation_type) in cases.items():
    action = env["ir.actions.server"].create(
        {
            "name": f"OU object lines {key}",
            "model_id": partner_model.id,
            "state": "object_write",
            "fields_lines": [
                (
                    0,
                    0,
                    {
                        "col1": fld.id,
                        "value": value,
                        "evaluation_type": evaluation_type,
                    },
                )
            ],
        }
    )
    env["ir.model.data"].create(
        {
            "module": "base",
            "name": f"ou_object_lines_{key}",
            "model": "ir.actions.server",
            "res_id": action.id,
            "noupdate": True,
        }
    )
env["ir.model.data"].create(
    {
        "module": "base",
        "name": "ou_object_lines_tag",
        "model": "res.partner.category",
        "res_id": tag.id,
        "noupdate": True,
    }
)
env.cr.commit()
