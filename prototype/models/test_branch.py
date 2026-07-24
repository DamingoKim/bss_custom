from odoo import fields, models, api


class TestBranch(models.Model):
    _name = "prototype.test.branch"
    _description = "Test Branch"

    test_main_id = fields.Many2one(
        "prototype.test.main",
        string="Family Name",
    )
    name = fields.Char(
        string="Name",
        required=True
    )
    age = fields.Integer()
    net_worth = fields.Float(string='Net Worth')

    is_wealthy = fields.Selection([
        ('A', 'Wealthy'),
        ('B', 'Not Wealthy'),
        ('C', 'None'),
        ('D', 'Undefined')
    ], default='C', compute='_compute_is_wealthy')


    @api.depends('net_worth')
    def _compute_is_wealthy(self):
        for record in self:
            if record.net_worth > 100:
                record.is_wealthy = 'A'
            elif record.net_worth < 100 and record.net_worth > 0:
                record.is_wealthy = 'B'
            elif record.net_worth == 0:
                record.is_wealthy = 'C'
            else:
                record.is_wealthy = 'D'