# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.tools import float_round


class StockKpiService(models.AbstractModel):
    """Point d'entrée UNIQUE pour tous les calculs KPI du module.

    Le dashboard (OWL), le rapport PDF (QWeb) et l'export Excel appellent
    tous les méthodes de ce service afin de garantir des chiffres
    strictement identiques sur les trois canaux, et de centraliser toute
    évolution future de la logique de calcul en un seul endroit.
    """
    _name = 'stock.kpi.service'
    _description = "Service de calcul des indicateurs de stock"

    # ------------------------------------------------------------------
    # Helpers de domaine
    # ------------------------------------------------------------------
    def _get_quant_domain(self, warehouse_id=False, category_id=False, company_id=False):
        domain = [
            ('location_id.usage', '=', 'internal'),
            ('quantity', '!=', 0),
        ]
        if company_id:
            domain.append(('company_id', '=', company_id))
        if warehouse_id:
            warehouse = self.env['stock.warehouse'].browse(warehouse_id)
            domain.append(('location_id', 'child_of', warehouse.view_location_id.id))
        if category_id:
            domain.append(('product_id.categ_id', 'child_of', category_id))
        return domain

    def _get_surstock_threshold(self, product, warehouse_id=False):
        """Seuil de surstock d'un produit (Logique en cascade à 4 niveaux) :
        1. Priorité absolue : Règle spécifique (orderpoint) pour ce Produit dans cet Entrepôt.
        2. Niveau Catégorie : Seuil spécifique pour la Catégorie du produit dans cet Entrepôt.
        3. Niveau Entrepôt : Seuil générique configuré sur la fiche de cet Entrepôt.
        4. Règle de repli : Configuration générale de la société (res.company).
        """
        if warehouse_id:
            # Niveau 4 : Spécifique au couple (Produit, Entrepôt)
            orderpoint = self.env['stock.warehouse.orderpoint'].sudo().search([
                ('product_id', '=', product.id),
                ('warehouse_id', '=', warehouse_id)
            ], limit=1)
            if orderpoint and orderpoint.product_max_qty:
                return orderpoint.product_max_qty

            # NOUVEAU Niveau 3 : Spécifique au couple (Catégorie du produit, Entrepôt)
            if product.categ_id:
                cat_threshold = self.env['stock.kpi.category.threshold'].sudo().search([
                    ('warehouse_id', '=', warehouse_id),
                    ('category_id', '=', product.categ_id.id)
                ], limit=1)
                if cat_threshold and cat_threshold.stock_kpi_surstock_threshold > 0.0:
                    return cat_threshold.stock_kpi_surstock_threshold

            # Niveau 2 : Seuil générique de l'entrepôt courant
            warehouse = self.env['stock.warehouse'].browse(warehouse_id)
            if hasattr(warehouse, 'stock_kpi_surstock_threshold') and warehouse.stock_kpi_surstock_threshold > 0.0:
                return warehouse.stock_kpi_surstock_threshold

        # Niveau 1 : Retour à la configuration générale de l'entreprise
        return self.env.company.stock_kpi_default_surstock_threshold or 0.0

    def _get_rupture_threshold(self, product, warehouse_id=False):
        """Seuil de rupture d'un produit (Logique en cascade à 4 niveaux) :
        1. Priorité absolue : Règle spécifique (orderpoint) pour ce Produit dans cet Entrepôt.
        2. Niveau Catégorie : Seuil spécifique pour la Catégorie du produit dans cet Entrepôt.
        3. Niveau Entrepôt : Seuil générique configuré sur la fiche de cet Entrepôt.
        4. Règle de repli : Configuration générale de la société (res.company).
        """
        if warehouse_id:
            # Niveau 4 : Spécifique au couple (Produit, Entrepôt)
            orderpoint = self.env['stock.warehouse.orderpoint'].sudo().search([
                ('product_id', '=', product.id),
                ('warehouse_id', '=', warehouse_id)
            ], limit=1)
            if orderpoint:
                return orderpoint.product_min_qty

            # NOUVEAU Niveau 3 : Spécifique au couple (Catégorie du produit, Entrepôt)
            if product.categ_id:
                cat_threshold = self.env['stock.kpi.category.threshold'].sudo().search([
                    ('warehouse_id', '=', warehouse_id),
                    ('category_id', '=', product.categ_id.id)
                ], limit=1)
                if cat_threshold and cat_threshold.stock_kpi_rupture_threshold > 0.0:
                    return cat_threshold.stock_kpi_rupture_threshold

            # Niveau 2 : Seuil générique de l'entrepôt courant
            warehouse = self.env['stock.warehouse'].browse(warehouse_id)
            if hasattr(warehouse, 'stock_kpi_rupture_threshold') and warehouse.stock_kpi_rupture_threshold > 0.0:
                return warehouse.stock_kpi_rupture_threshold

        # Niveau 1 : Retour à la configuration générale de l'entreprise
        return getattr(self.env.company, 'stock_kpi_default_rupture_threshold', 0.0)

    def _get_product_status(self, product, qty_on_hand, warehouse_id=False):
        """Retourne 'rupture' / 'surstock' / 'ok' pour un produit donné en évaluant la cascade."""
        if qty_on_hand <= self._get_rupture_threshold(product, warehouse_id):
            return 'rupture'
        surstock_threshold = self._get_surstock_threshold(product, warehouse_id)
        if surstock_threshold and qty_on_hand > surstock_threshold:
            return 'surstock'
        return 'ok'

    # ------------------------------------------------------------------
    # Lignes produit consolidées (base commune dashboard / PDF / Excel)
    # ------------------------------------------------------------------
    @api.model
    def get_product_lines(self, warehouse_id=False, category_id=False, company_id=False):
        """Retourne une ligne par produit avec quantité, valeur et statut.
        C'est la structure de données PIVOT utilisée par toutes les sorties.
        """
        company_id = company_id or self.env.company.id
        domain = self._get_quant_domain(warehouse_id, category_id, company_id)
        quants = self.env['stock.quant'].sudo().search(domain)

        # Structure temporaire pour regrouper les données par produit ET par entrepôt résolu
        product_data = {}
        for quant in quants:
            product = quant.product_id
            # On détermine l'ID de l'entrepôt pour la ligne en cours de traitement
            current_wh_id = warehouse_id or (quant.warehouse_id.id if quant.warehouse_id else False)

            # La clé composite (product_id, warehouse_id) assure une isolation parfaite du calcul de statut
            key = (product.id, current_wh_id)
            if key not in product_data:
                product_data[key] = {
                    'product': product,
                    'warehouse_id': current_wh_id,
                    'qty': 0.0,
                }
            product_data[key]['qty'] += quant.quantity

        lines = []
        for data in product_data.values():
            product = data['product']
            current_wh_id = data['warehouse_id']
            qty = data['qty']
            cost = product.standard_price or 0.0
            value = float_round(qty * cost, precision_digits=2)

            # Évaluation précise du statut selon l'entrepôt lié
            status = self._get_product_status(product, qty, current_wh_id)

            lines.append({
                'product_id': product.id,
                'default_code': product.default_code or '',
                'name': product.display_name,
                'category': product.categ_id.display_name,
                'qty': qty,
                'cost': cost,
                'value': value,
                'status': status,
            })
        # Tri : ruptures d'abord, puis surstocks, puis OK, alphabétique ensuite
        status_order = {'rupture': 0, 'surstock': 1, 'ok': 2}
        lines.sort(key=lambda l: (status_order.get(l['status'], 3), l['name']))
        return lines

    # ------------------------------------------------------------------
    # KPI de synthèse
    # ------------------------------------------------------------------
    @api.model
    def get_kpi_summary(self, warehouse_id=False, category_id=False, company_id=False):
        lines = self.get_product_lines(warehouse_id, category_id, company_id)
        total_value = sum(l['value'] for l in lines)
        total_articles = len(lines)
        ruptures = [l for l in lines if l['status'] == 'rupture']
        surstocks = [l for l in lines if l['status'] == 'surstock']
        return {
            'total_value': total_value,
            'total_articles': total_articles,
            'rupture_count': len(ruptures),
            'surstock_count': len(surstocks),
            'currency_symbol': self.env.company.currency_id.symbol,
        }

    # ------------------------------------------------------------------
    # Répartition par catégorie (bar chart)
    # ------------------------------------------------------------------
    @api.model
    def get_category_breakdown(self, warehouse_id=False, category_id=False, company_id=False):
        lines = self.get_product_lines(warehouse_id, category_id, company_id)
        breakdown = {}
        for line in lines:
            cat = line['category']
            breakdown.setdefault(cat, 0.0)
            breakdown[cat] += line['value']
        result = [{'category': cat, 'value': val} for cat, val in breakdown.items()]
        result.sort(key=lambda r: r['value'], reverse=True)
        return result

    # ------------------------------------------------------------------
    # Listes d'alertes (ruptures / surstocks) pour dashboard, cron, PDF
    # ------------------------------------------------------------------
    @api.model
    def get_stock_alerts(self, warehouse_id=False, category_id=False, company_id=False):
        lines = self.get_product_lines(warehouse_id, category_id, company_id)
        ruptures = [l for l in lines if l['status'] == 'rupture']
        surstocks = [l for l in lines if l['status'] == 'surstock']
        return {'ruptures': ruptures, 'surstocks': surstocks}

    # ------------------------------------------------------------------
    # Payload unique consommé par le dashboard OWL
    # ------------------------------------------------------------------
    @api.model
    def get_dashboard_data(self, warehouse_id=False, category_id=False):
        company_id = self.env.company.id
        kpi = self.get_kpi_summary(warehouse_id, category_id, company_id)
        breakdown = self.get_category_breakdown(warehouse_id, category_id, company_id)
        alerts = self.get_stock_alerts(warehouse_id, category_id, company_id)
        return {
            'kpi': kpi,
            'breakdown': breakdown,
            'alerts': alerts,
        }