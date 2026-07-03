/** @odoo-module **/

import { Component } from "@odoo/owl";

/**
 * Carte KPI réutilisable (valeur + libellé + variante de couleur).
 * Utilisée pour les 4 indicateurs du dashboard, et facilement réutilisable
 * pour tout futur KPI additionnel.
 */
export class KpiCard extends Component {
    static template = "stock_kpi_analytics.KpiCard";
    static props = {
        label: String,
        value: String,
        sub: { type: String, optional: true },
        variant: { type: String, optional: true }, // blue | red | orange | green
    };
    static defaultProps = {
        variant: "blue",
        sub: "",
    };
}