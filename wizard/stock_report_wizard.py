# -*- coding: utf-8 -*-
from odoo import api, fields, models


class StockReportWizard(models.TransientModel):
    _name = 'stock.report.wizard'
    _description = "Assistant de génération du rapport d'état du stock"

    date_analysis = fields.Date(
        string="Date d'analyse",
        default=fields.Date.context_today,
        required=True,
    )
    warehouse_id = fields.Many2one(
        'stock.warehouse',
        string="Entrepôt",
        help="Laisser vide pour inclure tous les entrepôts.",
    )
    category_id = fields.Many2one(
        'product.category',
        string="Catégorie",
        help="Laisser vide pour inclure toutes les catégories.",
    )
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        required=True,
    )

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref(
            'stock_kpi_analytics.action_report_stock_analysis'
        ).report_action(self)

    def action_export_excel(self):
        self.ensure_one()
        url = (
            '/stock_kpi_analytics/export_excel'
            f'?warehouse_id={self.warehouse_id.id or ""}'
            f'&category_id={self.category_id.id or ""}'
            f'&date={self.date_analysis}'
            f'&company_id={self.company_id.id}'
        )
        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'self',
        }
