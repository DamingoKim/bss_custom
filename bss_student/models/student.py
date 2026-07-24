from datetime import date

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class BssStudent(models.Model):
    _name = "bss.student"
    _description = "Student"
    _rec_name = "name"

    name = fields.Char(string="Student Name", required=True)
    student_number = fields.Char(
        string="Student Number",
        readonly=True,
        copy=False,
        default="New",
    )
    dob = fields.Date(string="Date of Birth")
    age = fields.Integer(string="Age", compute="_compute_age", store=True)
    roll_number = fields.Char(string="Roll Number")
    gender = fields.Selection(
        [
            ("male", "Male"),
            ("female", "Female"),
            ("other", "Other"),
        ],
        string="Gender",
    )
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    photo = fields.Binary(string="Photo")
    class_id = fields.Many2one("bss.class", string="Class")
    subject_ids = fields.Many2many("bss.subject", string="Subjects")
    attendance_ids = fields.One2many(
        "bss.attendance",
        "student_id",
        string="Attendance",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Related Contact",
        # readonly=True,
        # copy=False,
        ondelete="set null",
    )
    user_id = fields.Many2one(
        "res.users",
        string="User",
        ondelete="set null",
    )

    @api.depends("dob")
    def _compute_age(self):
        today = date.today()
        for rec in self:
            if rec.dob:
                rec.age = today.year - rec.dob.year - (
                    (today.month, today.day) < (rec.dob.month, rec.dob.day)
                )
            else:
                rec.age = 0

    @api.onchange("class_id")
    def _onchange_class_id(self):
        for rec in self:
            if rec.class_id:
                rec.subject_ids = rec.class_id.subject_ids
            else:
                rec.subject_ids = [(5, 0, 0)]

    @api.constrains("roll_number")
    def _check_unique_roll_number(self):
        for rec in self:
            if rec.roll_number:
                existing = self.search([
                    ("roll_number", "=", rec.roll_number),
                    ("id", "!=", rec.id)
                ], limit=1)

                if existing:
                    raise ValidationError("Roll number must be unique.")
                
    @api.model_create_multi
    def create(self, vals_list):
        # 여러 학생을 한 번에 생성할 수 있으므로
        # vals_list의 각 dict를 하나씩 처리
        for vals in vals_list:
            if vals.get("student_number", "New") == "New":
                vals["student_number"] = (
                    self.env["ir.sequence"].next_by_code("bss.student.seq") or "New"
                )

        students = super().create(vals_list)

        # 생성된 각 학생에 대해 partner 동기화
        for student in students:
            student._sync_partner_create_or_update()

        return students

    def write(self, vals):
        result = super().write(vals)
        for rec in self:
            rec._sync_partner_create_or_update()
        return result


    def _sync_partner_create_or_update(self):
        for rec in self:
            partner_vals = {
                "name": rec.name,
                "email": rec.email,
                "phone": rec.phone,
                "is_student": True,
                "student_id": rec.id,
            }

            if rec.partner_id:
                rec.partner_id.write(partner_vals)
            else:
                partner = self.env["res.partner"].create(partner_vals)
                rec.partner_id = partner.id

    def action_create_user_from_contact(self):
        for rec in self:
            if not rec.partner_id:
                raise ValidationError("Please set a Contact first.")
            if rec.user_id:
                raise ValidationError("This student already has a linked user.")
            if not rec.partner_id.email:
                raise ValidationError("The contact must have an email.")

            existing_user = self.env["res.users"].search(
                [("login", "=", rec.partner_id.email)],
                limit=1,
            )
            if existing_user:
                raise ValidationError("A user with this login already exists.")

            user = self.env["res.users"].sudo().create({
                "name": rec.partner_id.name,
                "login": rec.partner_id.email,
                "partner_id": rec.partner_id.id,
            })
            rec.user_id = user.id