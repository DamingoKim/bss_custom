# Odoo의 field, model 기능 가져오기
from odoo import fields, models, api
from odoo.exceptions import ValidationError


# 반(Class) 모델 정의
class BssClass(models.Model):
    # DB 내부 모델명
    _name = "bss.class"

    # 사람이 읽는 설명
    _description = "Class"

    # 반 이름
    name = fields.Char(string="Class Name", required=True)

    # 반 코드
    code = fields.Char(string="Class Code", required=True)

    # 반에 연결된 과목들
    # Many2many = 한 반에 여러 과목 가능 / 한 과목도 여러 반에 연결 가능
    subject_ids = fields.Many2many(
        "bss.subject",
        string="Subjects",
    )

    @api.constrains("code")
    def _check_unique_class_code(self):
        for rec in self:
            if rec.code:
                existing = self.search([
                    ("code", "=", rec.code),
                    ("id", "!=", rec.id)
                ], limit=1)

                if existing:
                    raise ValidationError("Class code must be unique.")

    # 드롭다운에서 보여줄 이름 형식 커스터마이징
    def name_get(self):
        result = []
        for rec in self:
            # code가 있으면 "Class A (A01)" 형태로 표시
            display_name = f"{rec.name} ({rec.code})" if rec.code else rec.name
            result.append((rec.id, display_name))
        return result