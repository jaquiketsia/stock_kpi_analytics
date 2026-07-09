# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    stock_kpi_default_rupture_threshold = fields.Float(
        string="Seuil de rupture par défaut",
        default=5.0,
        help="Utilisé au niveau global si aucune règle par entrepôt ou par article n'est définie.",
    )
    stock_kpi_default_surstock_threshold = fields.Float(
        string="Seuil de surstock par défaut",
        default=100.0,
        help="Utilisé au niveau global si aucune règle par entrepôt ou par article n'est définie.",
    )
    stock_kpi_alert_user_id = fields.Many2one(
        'res.users',
        string="Responsable des alertes de stock",
        help="Utilisateur assigné automatiquement lors de la génération "
             "des activités et emails d'alerte (rupture / surstock).",
    )


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    stock_kpi_default_rupture_threshold = fields.Float(
        related='company_id.stock_kpi_default_rupture_threshold',
        readonly=False,
        string="Seuil de rupture par défaut",
    )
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


class StockWarehouse(models.Model):
    """Extension de l'entrepôt pour permettre une configuration intermédiaire :
    S'applique à TOUS les articles de CET entrepôt si aucune règle spécifique par article n'existe.
    """
    _inherit = 'stock.warehouse'

    stock_kpi_rupture_threshold = fields.Float(
        string="Seuil de rupture de l'entrepôt",
        default=0.0,
        help="Seuil par défaut pour tous les articles de cet entrepôt.",
    )
    stock_kpi_surstock_threshold = fields.Float(
        string="Seuil de surstock de l'entrepôt",
        default=0.0,
        help="Seuil par défaut pour tous les articles de cet entrepôt.",
    )

    # LE CHAMP MANQUANT ÉTAIT ICI : Liaison pour l'onglet par catégorie
    stock_kpi_category_threshold_ids = fields.One2many(
        'stock.kpi.category.threshold',
        'warehouse_id',
        string="Seuils KPI par Catégorie",
        help="Permet de définir des seuils de rupture/surstock pour une catégorie spécifique au sein de cet entrepôt."
    )