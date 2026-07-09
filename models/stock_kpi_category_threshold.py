# -*- coding: utf-8 -*-
from odoo import fields, models


class StockKpiCategoryThreshold(models.Model):
    """Nouveau niveau de cascade : Seuils configurés pour une catégorie d'articles
    spécifique au sein d'un entrepôt donné.
    """
    _name = 'stock.kpi.category.threshold'
    _description = "Seuils KPI par Entrepôt et Catégorie"
    _order = 'warehouse_id, category_id'

    warehouse_id = fields.Many2one(
        'stock.warehouse',
        string="Entrepôt",
        required=True,
        ondelete='cascade'
    )
    category_id = fields.Many2one(
        'product.category',
        string="Catégorie d'articles",
        required=True,
        ondelete='cascade'
    )
    stock_kpi_rupture_threshold = fields.Float(
        string="Seuil de rupture",
        default=0.0
    )
    stock_kpi_surstock_threshold = fields.Float(
        string="Seuil de surstock",
        default=0.0
    )

    _sql_constraints = [
        ('warehouse_category_uniq', 'unique(warehouse_id, category_id)',
         "Une configuration existe déjà pour cette catégorie dans cet entrepôt !")
    ]