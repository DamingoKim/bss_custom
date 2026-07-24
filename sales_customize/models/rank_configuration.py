from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SalesRankConfiguration(models.Model):
    _name = "sales.rank.configuration"
    _description = "Sales Rank Configuration"
    _order = "sequence, id"

    name = fields.Char(string="Rank Name", required=True)
    code = fields.Char(string="Rank Code", required=True)
    active = fields.Boolean(default=True)
    is_default = fields.Boolean(string="Default Rank")
    discount_percentage = fields.Float(string="Discount Percentage", default=0.0)
    sequence = fields.Integer(string="Sequence", default=10)

    line_ids = fields.One2many(
        "sales.rank.configuration.line",
        "rank_id",
        string="Quantity Range Lines",
    )

    _sql_constraints = [
        ("unique_sales_rank_code", "unique(code)", "Rank code must be unique."),
    ]

    @api.constrains("discount_percentage")
    def _check_discount_percentage(self):
        for record in self:
            if record.discount_percentage < 0 or record.discount_percentage > 100:
                raise ValidationError("Discount percentage must be between 0 and 100.")

    @api.constrains("is_default")
    def _check_single_default_rank(self):
        for record in self:
            if record.is_default:
                duplicate_default = self.search([
                    ("id", "!=", record.id),
                    ("is_default", "=", True),
                ], limit=1)
                if duplicate_default:
                    raise ValidationError("Only one rank can be set as default at a time.")

    @api.constrains("code")
    def _check_duplicate_code(self):
        for record in self:
            if record.code:
                duplicate_code = self.search([
                    ("id", "!=", record.id),
                    ("code", "=", record.code),
                ], limit=1)
                if duplicate_code:
                    raise ValidationError("No duplicate Rank Code is allowed.")

    def _match_total_qty(self, total_qty):
        self.ensure_one()
        return self.line_ids.filtered(
            lambda line: line.from_qty <= total_qty <= line.to_qty
        )[:1]


class SalesRankConfigurationLine(models.Model):
    _name = "sales.rank.configuration.line"
    _description = "Sales Rank Configuration Line"
    _order = "from_qty asc, id"

    rank_id = fields.Many2one(
        "sales.rank.configuration",
        string="Rank",
        required=True,
        ondelete="cascade",
    )
    from_qty = fields.Float(string="From Quantity", required=True)
    to_qty = fields.Float(string="To Quantity", required=True)

    @api.constrains("from_qty", "to_qty")
    def _check_quantity_range(self):
        for record in self:
            if record.from_qty < 0:
                raise ValidationError("From Quantity cannot be negative.")
            if record.to_qty < record.from_qty:
                raise ValidationError("To Quantity must be greater than or equal to From Quantity.")