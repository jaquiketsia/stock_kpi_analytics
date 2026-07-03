# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    stock_kpi_default_surstock_threshold = fields.Float(
        string="Seuil de surstock par défaut",
        default=100.0,
        help="Utilisé comme seuil de surstock pour les produits sans règle "
             "de réapprovisionnement (stock.warehouse.orderpoint) définie.",
    )
    stock_kpi_alert_user_id = fields.Many2one(
        'res.users',
        string="Responsable des alertes de stock",
        help="Utilisateur assigné automatiquement lors de la génération "
             "des activités et emails d'alerte (rupture / surstock).",
    )


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    stock_kpi_default_surstock_threshold = fields.Float(
        related='company_id.stock_kpi_default_surstock_threshold',
        readonly=False,
        string="Seuil de surstock par défaut",
    )
    stock_kpi_alert_user_id = fields.Many2one(
        related='company_id.stock_kpi_alert_user_id',
        readonly=False,
        string="Responsable des alertes de stock",
    )