# Odoo의 field, model 기능 가져오기
from odoo import fields, models


# 과목 모델 정의
class BssSubject(models.Model):
    # DB 내부 모델명
    _name = "bss.subject"

    # 사람이 읽는 설명
    _description = "Subject"

    # 과목 이름
    name = fields.Char(string="Subject Name", required=True)