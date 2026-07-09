# -*- coding: utf-8 -*-
from odoo import models, fields, api


class StockQuant(models.Model):
    _inherit = 'stock.quant'

    @api.model_create_multi
    def create(self, vals_list):
        quants = super(StockQuant, self).create(vals_list)
        for quant in quants:
            quant._check_instant_rupture()
        return quants

    def write(self, vals):
        res = super(StockQuant, self).write(vals)
        # On se déclenche dès que la quantité physique ou réservée bouge
        if 'quantity' in vals or 'reserved_quantity' in vals:
            for quant in self:
                quant._check_instant_rupture()
        return res

    def _check_instant_rupture(self):
        """Vérifie le stock par rapport aux seuils de l'entrepôt ou de la catégorie"""
        for record in self:
            # On ne vérifie que les stocks internes (physiques)
            if record.location_id.usage == 'internal':
                quantite_dispo = record.quantity - record.reserved_quantity

                # 1. Trouver l'entrepôt lié à cet emplacement de stock
                warehouse = record.location_id.warehouse_id
                if not warehouse:
                    # Sécurité si l'emplacement n'est pas directement lié, on prend le premier de la société
                    warehouse = self.env['stock.warehouse'].search([('company_id', '=', record.company_id.id)], limit=1)

                if not warehouse:
                    continue

                # 2. Déterminer le seuil de rupture (Par catégorie d'abord, sinon par défaut sur l'entrepôt)
                seuil_rupture = warehouse.stock_kpi_rupture_threshold  # Seuil par défaut de l'entrepôt

                product = record.product_id
                category = product.categ_id

                # On cherche si cette catégorie a un seuil spécifique dans le tableau du gestionnaire
                specific_threshold = warehouse.stock_kpi_category_threshold_ids.filtered(
                    lambda t: t.category_id.id == category.id
                )
                if specific_threshold:
                    seuil_rupture = specific_threshold[0].stock_kpi_rupture_threshold

                # 3. Si on passe en dessous du seuil, on déclenche l'alerte e-mail !
                if quantite_dispo <= seuil_rupture:
                    # On prépare la structure attendue par ton service/template
                    product_data = {
                        'name': product.name,           # <-- CORRECTION : Ajouté pour le template QWeb
                        'qty': quantite_dispo,          # <-- CORRECTION : Ajouté pour le template QWeb
                        'product_id': product,
                        'quantite_dispo': quantite_dispo,
                        'seuil_rupture': seuil_rupture,
                        'location_id': record.location_id,
                    }

                    # On appelle ton AbstractModel existant pour envoyer le mail
                    alert_tool = self.env['stock.kpi.alert']
                    company = record.company_id or self.env.company
                    responsible = company.stock_kpi_alert_user_id or self.env.user

                    alert_tool._send_alert_email(
                        company=company,
                        responsible=responsible,
                        ruptures=[product_data],  # On lui passe l'article actuel
                        surstocks=[]
                    )