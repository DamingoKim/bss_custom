from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "create_date desc"
    _inherit = ["mail.thread", "mail.activity.mixin"]  # Chatter 활성화

    # -------------------------
    # Relations
    # -------------------------
    property_type_id = fields.Many2one(
        "estate.property.type",
        string="Property Type",
    )

    tag_ids = fields.Many2many(
        "estate.property.tag",
        string="Tags",
    )

    offer_ids = fields.One2many(
        "estate.property.offer",
        "property_id",
        string="Offers",
        copy=False,
    )

    buyer_id = fields.Many2one(
        "res.partner",
        string="Buyer",
        copy=False,
    )

    seller_id = fields.Many2one(
        "res.users",
        string="Salesperson",
        default=lambda self: self.env.user,   
        # 현재 로그인 유저가 기본값
        # 옵션(추천): 내부 사용자만 선택되게 제한
        domain=[("share", "=", False)],
    )

    # -------------------------
    # Basic Fields
    # -------------------------
    name = fields.Char(required=True, string="Property Name")
    postcode = fields.Char()

    date_availability = fields.Date(string="Available From", default=fields.Date.today)

    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)

    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer(string="Number of Facades")

    total_area = fields.Integer(string="Total Area (sqm)")

    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer(string="Garden Area (sqm)")

    garden_orientation = fields.Selection(
        [
            ("north", "North"),
            ("south", "South"),
            ("east", "East"),
            ("west", "West"),
        ]
    )
    description = fields.Text()

    active = fields.Boolean(default=True)

    # -------------------------
    # Computed Fields
    # -------------------------
    best_price = fields.Float(
        string="Best Offer",
        compute="_compute_best_price",
    )

    state = fields.Selection(
        [
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("canceled", "Canceled"),
            ("sold", "Sold"),
        ],
        default="new",
        required=True,
    )

    price_per_sqm = fields.Float(string="Price per sqm", compute="_compute_price_per_sqm", store=True)


    # -------------------------
    # Compute Methods
    # -------------------------
    @api.depends("offer_ids.price", "total_area", "expected_price")
    def _compute_price_per_sqm(self):
        for record in self:
            record.price_per_sqm = (
                record.expected_price / record.total_area
                if record.total_area
                else 0.0
            )

    def _compute_best_price(self):
        for record in self:
            prices = record.offer_ids.mapped("price")
            record.best_price = max(prices) if prices else 0.0


    # -------------------------
    # Constraints
    # -------------------------
    @api.constrains("selling_price", "expected_price")
    def _check_selling_price(self):
        for record in self:
            if (
                record.selling_price
                and record.expected_price
                and record.selling_price < 0.9 * record.expected_price
            ):
                raise ValidationError(
                    "Selling price cannot be lower than 90% of the expected price."
                )
    
    def action_mark_as_sold(self):
        for record in self:
            if record.state == "canceled":
                raise ValidationError(
                    "Canceled property cannot be sold."
                )
            record.state = "sold"

    def action_cancel_property(self):
        for record in self:
            if record.state == "sold":
                raise ValidationError(
                    "Sold property cannot be canceled."
                )
            record.state = "canceled"

    def action_set_to_new(self):
        for record in self:
            # 선택: sold는 new로 되돌리면 안 되게 막고 싶으면 이 검증을 유지
            if record.state == "sold":
                raise ValidationError("Sold property cannot be reset to New.")
            record.state = "new"

    def action_open_sell_wizard(self):
        return {
            "name": "Sell Property",
            "type": "ir.actions.act_window",
            "res_model": "estate.property.sell.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_property_id": self.id,
            },
        }
    
    def action_sell(self):
        """Sell button entrypoint:
        - if required info missing -> open wizard popup
        - else -> mark as sold directly
        """
        self.ensure_one()

        missing_buyer = not self.buyer_id
        missing_price = not self.selling_price  # 0.0 or False treated as missing

        if missing_buyer or missing_price:
            return {
                "name": "Complete Sale Info",
                "type": "ir.actions.act_window",
                "res_model": "estate.property.sell.wizard",
                "view_mode": "form",
                "target": "new",
                "context": {
                    "default_property_id": self.id,
                    "default_need_buyer": missing_buyer,
                    "default_need_price": missing_price,
                    # 미리 값이 있으면 기본값으로 채워주기
                    "default_buyer_id": self.buyer_id.id if self.buyer_id else False,
                    "default_selling_price": self.selling_price if self.selling_price else self.expected_price,
                },
            }

        # 빈칸 없으면 기존 로직 그대로 sold 처리
        return self.action_mark_as_sold()
    
    def cron_count_offer_received(self):
        count = self.search_count([("state", "=", "offer_received")])
        _logger.info("[CRON TEST] Offer Received properties count: %s", count)

    def write(self, vals):
        # 1) 변경 전 가격 저장 (레코드별로)
        old_prices = {}
        if "expected_price" in vals:
            for rec in self:
                old_prices[rec.id] = rec.expected_price or 0.0

        # 2) 실제 write 실행
        res = super().write(vals)

        # 3) 변경 후 가격 비교 + 10% 이상 하락이면 Internal Note 남기기
        if "expected_price" in vals:
            for rec in self:
                old = old_prices.get(rec.id, 0.0)
                new = rec.expected_price or 0.0

                # old가 0이면 퍼센트 계산 불가 → 스킵
                if old > 0 and new < old:
                    drop_ratio = (old - new) / old  # 예: 0.12 = 12% 하락
                    if drop_ratio > 0.10:
                        rec.message_post(
                            body="Large price drop detected!",
                            message_type="comment",
                            subtype_xmlid="mail.mt_note",  # Internal Note
                        )

        return res

    @api.onchange("bedrooms")
    def _onchange_bedrooms(self):
        for record in self:
            if record.bedrooms and record.bedrooms >= 5:
                record.description = "Luxury Mansion"
            else:
                record.description = False