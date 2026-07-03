# -*- coding: utf-8 -*-
from odoo import api, models


class ReportStockAnalysis(models.AbstractModel):
    """Report model QWeb : prépare exactement la même structure de données
    que le dashboard et l'export Excel, via stock.kpi.service.
    """
    _name = 'report.stock_kpi_analytics.report_stock_analysis_document'
    _description = "Rapport d'analyse d'inventaire (PDF)"

    @api.model
    def _get_report_values(self, docids, data=None):
        wizard = self.env['stock.report.wizard'].browse(docids)
        service = self.env['stock.kpi.service']

        results = []
        for record in wizard:
            lines = service.get_product_lines(
                warehouse_id=record.warehouse_id.id,
                category_id=record.category_id.id,
                company_id=record.company_id.id,
            )
            kpi = service.get_kpi_summary(
                warehouse_id=record.warehouse_id.id,
                category_id=record.category_id.id,
                company_id=record.company_id.id,
            )
            total_qty = sum(l['qty'] for l in lines)
            total_value = sum(l['value'] for l in lines)
            results.append({
                'wizard': record,
                'lines': lines,
                'kpi': kpi,
                'total_qty': total_qty,
                'total_value': total_value,
            })

        return {
            'doc_ids': docids,
            'doc_model': 'stock.report.wizard',
            'docs': wizard,
            'report_data': {r['wizard'].id: r for r in results},
        }