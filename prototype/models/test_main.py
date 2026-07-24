from odoo import fields, models, api
from odoo.exceptions import UserError


class TestMain(models.Model):
    _name = "prototype.test.main"
    _description = "Test Main"
    _rec_name = "basic_info"

    name = fields.Many2one(
        "res.users",
        string="Usersssss",
        readonly=True,
        default="New User"
    )
    user_number = fields.Char(
        string='User Number',
        required=True
    )
    age = fields.Integer()
    basic_info = fields.Char(string="Family Name")
    net_worth = fields.Float(string="Net Worth")
    family_branch = fields.One2many(
        "prototype.test.branch",
        "test_main_id",
    )
    registry_date = fields.Datetime(
        string='Registry Date', 
        default= fields.Datetime.now, 
        readonly=True
    )
    user_preference = fields.Text(string="User Reference")
    premium_user = fields.Boolean(string="Premium User")
    user_type = fields.Selection([
        ('A', 'Admin'),
        ('B', 'Basic'),
        ('C', 'Customer'),
        ('D', 'Premium'),
    ], string='User Type'
    )

    status = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('cancel', 'Cancelled'),
    ], default='draft')
    

    avg_networth = fields.Integer(
        string='Average Net Worth',
        compute='_compute_average_networth', 
        store=True
    )

    def action_submit(self):
        for rec in self:
            rec.status = 'confirmed'
    
    def action_cancel(self):
        for rec in self:
            rec.status = 'cancel'
    
    def action_draft(self):
        for rec in self:
            rec.status = 'draft'


    @api.onchange('age', 'net_worth')
    def _compute_average_networth(self):
        for record in self:
            if record.age:
                record.avg_networth = record.net_worth / record.age
            else:
                record.avg_networth = 0