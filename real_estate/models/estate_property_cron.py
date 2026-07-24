import logging
from odoo import models

_logger = logging.getLogger(__name__)

class EstatePropertyCron(models.Model):
    _inherit = "estate.property"

    def cron_count_offer_received(self):
        count = self.search_count([("state", "=", "offer_received")])
        _logger.info("Offer Received properties count: %s", count)