from odoo import api, fields, models


class BssAttendance(models.Model):
    _name = "bss.attendance"
    _description = "Attendance"

    attendance_number = fields.Char(
        string="Attendance Number",
        readonly=True,
        copy=False,
        default="New",
    )

    student_id = fields.Many2one(
        "bss.student",
        string="Student",
        required=True,
        ondelete="cascade",
    )

    status = fields.Selection(
        [
            ("present", "Present"),
            ("absent", "Absent"),
            ("leave", "Leave"),
        ],
        string="Status",
        required=True,
        default="present",
    )

    checkin_time = fields.Datetime(string="Check In")
    checkout_time = fields.Datetime(string="Check Out")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("attendance_number", "New") == "New":
                vals["attendance_number"] = (
                    self.env["ir.sequence"].next_by_code("bss.attendance.seq") or "New"
                )
        return super().create(vals_list)