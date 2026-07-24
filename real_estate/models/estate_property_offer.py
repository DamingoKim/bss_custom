from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Property Offer"
    _order = "id asc"   # ✅ 입력 순서 그대로 UI 표시

    # ------------------------
    # BASIC FIELDS
    # ------------------------

    price = fields.Float(required=True)

    partner_id = fields.Many2one(
        "res.partner",
        string="Buyer",
        required=True,
    )

    property_id = fields.Many2one(
        "estate.property",
        string="Property",
        required=True,
        ondelete="cascade",
    )

    validity = fields.Integer(default=7)

    date_deadline = fields.Date(
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
        store=True,
    )

    state = fields.Selection(
        [
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )

    # ------------------------
    # DATE COMPUTE
    # ------------------------

    @api.depends("validity")
    def _compute_date_deadline(self):
        for offer in self:
            offer.date_deadline = (
                fields.Date.today()
                + relativedelta(days=offer.validity or 0)
            )

    def _inverse_date_deadline(self):
        for offer in self:
            if offer.date_deadline:
                delta = offer.date_deadline - fields.Date.today()
                offer.validity = delta.days
            else:
                offer.validity = 0

    # =====================================================
    # CREATE  (SAVE → THEN VALIDATE)
    # =====================================================

    @api.model_create_multi
    def create(self, vals_list):

        # properrty if sold or canceled, offer creation is forbidden
        for vals in vals_list:
            property_id = self.env["estate.property"].browse(
                vals.get("property_id")
            )

            if property_id.state in ("sold", "canceled"):
                raise ValidationError(
                    "You cannot create offers on a sold or canceled property."
                )

        # ✅ 먼저 DB 저장
        offers = super().create(vals_list)

        # ✅ DB 기준 검증
        offers._validate_after_save()

        # property 상태 업데이트
        offers.mapped("property_id").filtered(
            lambda p: p.state == "new"
        ).write({"state": "offer_received"})

        return offers

    # =====================================================
    # WRITE (UPDATE ALSO VALIDATED)
    # =====================================================

    def write(self, vals):

        res = super().write(vals)

        # ✅ 수정 후 DB 기준 검증
        self._validate_after_save()

        return res

    # =====================================================
    # CORE VALIDATION (REAL LOGIC)
    # =====================================================

    def _validate_after_save(self):

        Offer = self.env["estate.property.offer"]

        for prop in self.mapped("property_id"):

            offers = Offer.search(
                [("property_id", "=", prop.id)],
                order="id asc",
            )

            last_price = 0

            for offer in offers:

                if offer.price <= 0:
                    raise ValidationError(
                        "Offer price must be strictly positive."
                    )

                if offer.price <= last_price:
                    raise ValidationError(
                        "Offer price must be higher than previous offers."
                    )

                last_price = offer.price

    # =====================================================
    # BUSINESS ACTIONS
    # =====================================================

    def action_accept(self):
        for offer in self:

            property = offer.property_id

            accepted_offer = self.search([
                ("property_id", "=", property.id),
                ("state", "=", "accepted"),
                ("id", "!=", offer.id),
            ])

            if accepted_offer:
                raise ValidationError(
                    "An offer has already been accepted."
                )

            (property.offer_ids - offer).write({
                "state": "refused"
            })

            offer.state = "accepted"

            property.write({
                "state": "sold",
                "selling_price": offer.price,
                "buyer_id": offer.partner_id.id,
            })

        return True

    def action_refuse(self):
        self.write({"state": "refused"})
        return True