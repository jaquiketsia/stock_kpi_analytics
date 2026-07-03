# -*- coding: utf-8 -*-
import io

from odoo import http
from odoo.http import request


class StockKpiExportController(http.Controller):

    @http.route('/stock_kpi_analytics/export_excel', type='http', auth='user')
    def export_excel(self, warehouse_id=None, category_id=None, date=None, company_id=None, **kwargs):
        import xlsxwriter

        env = request.env
        service = env['stock.kpi.service']

        warehouse_id = int(warehouse_id) if warehouse_id else False
        category_id = int(category_id) if category_id else False
        company_id = int(company_id) if company_id else env.company.id

        warehouse = env['stock.warehouse'].browse(warehouse_id) if warehouse_id else False
        category = env['product.category'].browse(category_id) if category_id else False

        lines = service.get_product_lines(warehouse_id, category_id, company_id)
        kpi = service.get_kpi_summary(warehouse_id, category_id, company_id)

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        sheet = workbook.add_worksheet("État du stock")

        # ------------------------------------------------------------
        # Formats (charte cohérente avec le dashboard / PDF : #714B67)
        # ------------------------------------------------------------
        fmt_title = workbook.add_format({
            'bold': True, 'font_size': 16, 'font_color': '#714B67',
        })
        fmt_subtitle = workbook.add_format({'font_size': 10, 'font_color': '#666666'})
        fmt_filters = workbook.add_format({
            'font_size': 10, 'font_color': '#555555', 'italic': True,
        })
        fmt_kpi_label = workbook.add_format({
            'bold': True, 'font_size': 9, 'font_color': '#666666',
            'align': 'center',
        })
        fmt_kpi_value_blue = workbook.add_format({
            'bold': True, 'font_size': 14, 'font_color': '#185FA5', 'align': 'center',
        })
        fmt_kpi_value_red = workbook.add_format({
            'bold': True, 'font_size': 14, 'font_color': '#A32D2D', 'align': 'center',
        })
        fmt_kpi_value_orange = workbook.add_format({
            'bold': True, 'font_size': 14, 'font_color': '#BA7517', 'align': 'center',
        })
        fmt_header = workbook.add_format({
            'bold': True, 'font_color': 'white', 'bg_color': '#714B67',
            'align': 'left', 'valign': 'vcenter', 'border': 1,
        })
        fmt_cell = workbook.add_format({'border': 1})
        fmt_cell_num = workbook.add_format({'border': 1, 'num_format': '#,##0'})
        fmt_cell_rupture = workbook.add_format({
            'border': 1, 'bg_color': '#FCEBEB', 'font_color': '#A32D2D', 'bold': True,
        })
        fmt_cell_surstock = workbook.add_format({
            'border': 1, 'bg_color': '#FAEEDA', 'font_color': '#854F0B', 'bold': True,
        })
        fmt_cell_ok = workbook.add_format({
            'border': 1, 'bg_color': '#E1F5EE', 'font_color': '#0F6E56', 'bold': True,
        })
        fmt_total = workbook.add_format({
            'bold': True, 'border': 1, 'bg_color': '#f8f9fa',
            'top': 2, 'bottom': 2, 'num_format': '#,##0',
        })

        # ------------------------------------------------------------
        # En-tête
        # ------------------------------------------------------------
        sheet.merge_range('A1:G1', "Rapport d'Analyse d'Inventaire", fmt_title)
        sheet.merge_range('A2:G2', "Module d'optimisation et suivi des KPI de stock", fmt_subtitle)
        filters_text = "Date : {} | Entrepôt : {} | Catégorie : {}".format(
            date or '', warehouse.name if warehouse else 'Tous les entrepôts',
            category.display_name if category else "Toutes les familles d'articles",
        )
        sheet.merge_range('A3:G3', filters_text, fmt_filters)

        # KPI
        sheet.merge_range('A5:B6', "Valeur Totale Stock", fmt_kpi_label)
        sheet.merge_range('C5:C6', kpi['total_value'], fmt_kpi_value_blue)
        sheet.merge_range('D5:E6', "Articles en Rupture", fmt_kpi_label)
        sheet.merge_range('F5:F6', kpi['rupture_count'], fmt_kpi_value_red)
        sheet.merge_range('G5:H6', "Articles en Surstock", fmt_kpi_label)
        sheet.merge_range('I5:I6', kpi['surstock_count'], fmt_kpi_value_orange)

        # ------------------------------------------------------------
        # Tableau
        # ------------------------------------------------------------
        headers = [
            'Code Réf', 'Article', 'Catégorie', 'Stock Dispo',
            "Prix d'Achat", 'Valeur Stock', 'Statut',
        ]
        header_row = 8
        for col, label in enumerate(headers):
            sheet.write(header_row, col, label, fmt_header)

        status_label = {'rupture': 'Rupture', 'surstock': 'Surstock', 'ok': 'OK'}
        status_format = {
            'rupture': fmt_cell_rupture,
            'surstock': fmt_cell_surstock,
            'ok': fmt_cell_ok,
        }

        row = header_row + 1
        total_qty = 0.0
        total_value = 0.0
        for line in lines:
            sheet.write(row, 0, line['default_code'], fmt_cell)
            sheet.write(row, 1, line['name'], fmt_cell)
            sheet.write(row, 2, line['category'], fmt_cell)
            sheet.write(row, 3, line['qty'], fmt_cell_num)
            sheet.write(row, 4, line['cost'], fmt_cell_num)
            sheet.write(row, 5, line['value'], fmt_cell_num)
            sheet.write(row, 6, status_label[line['status']], status_format[line['status']])
            total_qty += line['qty']
            total_value += line['value']
            row += 1

        sheet.write(row, 0, 'TOTAL', fmt_total)
        sheet.write(row, 1, '', fmt_total)
        sheet.write(row, 2, '', fmt_total)
        sheet.write(row, 3, total_qty, fmt_total)
        sheet.write(row, 4, '', fmt_total)
        sheet.write(row, 5, total_value, fmt_total)
        sheet.write(row, 6, '', fmt_total)

        sheet.set_column('A:A', 14)
        sheet.set_column('B:B', 28)
        sheet.set_column('C:C', 16)
        sheet.set_column('D:F', 14)
        sheet.set_column('G:G', 12)

        workbook.close()
        output.seek(0)

        filename = "Etat_Stock_{}.xlsx".format(date or '')
        headers_resp = [
            ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
        ]
        return request.make_response(output.read(), headers=headers_resp)