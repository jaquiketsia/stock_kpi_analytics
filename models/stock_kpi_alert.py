# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class StockKpiAlert(models.AbstractModel):
    """Génère les alertes automatiques de rupture et de surstock :
    - une activité Odoo assignée au(x) responsable(s) configuré(s)
    - un email récapitulatif basé sur un template QWeb (mail.template)

    Appelé par le cron 'ir_cron_stock_kpi_alert' défini dans data/ir_cron_data.xml.
    """
    _name = 'stock.kpi.alert'
    _description = "Générateur d'alertes automatiques de stock"

    @api.model
    def _cron_check_stock_alerts(self):
        companies = self.env['res.company'].search([])
        for company in companies:
            self.with_company(company)._run_alert_for_company(company)

    def _run_alert_for_company(self, company):
        service = self.env['stock.kpi.service']
        alerts = service.get_stock_alerts(company_id=company.id)
        ruptures = alerts['ruptures']
        surstocks = alerts['surstocks']

        if not ruptures and not surstocks:
            return

        responsible = company.stock_kpi_alert_user_id or self.env.user
        self._create_activity(company, responsible, ruptures, surstocks)
        self._send_alert_email(company, responsible, ruptures, surstocks)

    # ------------------------------------------------------------------
    # Activité
    # ------------------------------------------------------------------
    def _create_activity(self, company, responsible, ruptures, surstocks):
        note_lines = []
        if ruptures:
            note_lines.append(_("%(count)s article(s) en rupture de stock.", count=len(ruptures)))
        if surstocks:
            note_lines.append(_("%(count)s article(s) en surstock.", count=len(surstocks)))

        activity_type = self.env.ref('mail.mail_activity_data_todo', raise_if_not_found=False)
        warehouse_model = self.env['stock.warehouse'].sudo()
        # On rattache l'activité au premier entrepôt de la société à défaut
        # d'un modèle "événement" dédié, pour rester réutilisable sans
        # créer de nouvelle table de persistance.
        anchor = warehouse_model.search([('company_id', '=', company.id)], limit=1)
        if not anchor:
            return
        anchor.activity_schedule(
            act_type_xmlid='mail.mail_activity_data_todo' if activity_type else False,
            summary=_("Alerte stock : ruptures et surstocks détectés"),
            note="<br/>".join(note_lines),
            user_id=responsible.id,
        )

    # ------------------------------------------------------------------
    # Email
    # ------------------------------------------------------------------
    def _send_alert_email(self, company, responsible, ruptures, surstocks):
        template = self.env.ref(
            'stock_kpi_analytics.mail_template_stock_kpi_alert', raise_if_not_found=False)
        if not template:
            return
        warehouse = self.env['stock.warehouse'].sudo().search(
            [('company_id', '=', company.id)], limit=1)
        if not warehouse:
            return
        ctx = {
            'stock_kpi_ruptures': ruptures,
            'stock_kpi_surstocks': surstocks,
            'stock_kpi_email_to': responsible.email,
        }
        template.with_context(**ctx).send_mail(
            warehouse.id, force_send=True,
            email_values={'email_to': responsible.email} if responsible.email else {},
        )