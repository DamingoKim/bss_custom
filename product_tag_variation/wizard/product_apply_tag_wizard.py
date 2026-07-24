from odoo import fields, models
from odoo.exceptions import UserError


class ProductApplyTagWizard(models.TransientModel):
    _name = "product.apply.tag.wizard"
    _description = "Apply Product Tags Wizard"

    tag_ids = fields.Many2many(
        comodel_name="product.tag",
        string="Tags",
        required=True,
    )

    def action_apply_tags(self):
        self.ensure_one()

        active_model = self.env.context.get("active_model")
        active_ids = self.env.context.get("active_ids", [])

        if active_model not in ["product.template", "product.product"]:
            raise UserError("This action only works for Product Templates or Product Variants.")

        records = self.env[active_model].browse(active_ids).exists()

        if not records:
            raise UserError("No valid product records selected.")

        if active_model == "product.template":
            self._apply_tags_to_templates(records)

        elif active_model == "product.product":
            self._apply_tags_to_variants(records)

        return {"type": "ir.actions.act_window_close"}

    def _apply_tags_to_templates(self, templates):
        for template in templates:
            template.product_tag_ids = [(4, tag.id) for tag in self.tag_ids]

            for variant in template.product_variant_ids:
                variant.additional_product_tag_ids = [(4, tag.id) for tag in self.tag_ids]

    def _apply_tags_to_variants(self, variants):
        for variant in variants:
            variant.additional_product_tag_ids = [(4, tag.id) for tag in self.tag_ids]