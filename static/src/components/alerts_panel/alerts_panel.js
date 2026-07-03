/** @odoo-module **/

import { Component, useState } from "@odoo/owl";

/**
 * Panneau d'alertes à onglets (Ruptures / Surstocks).
 * Reçoit les listes déjà calculées par stock.kpi.service côté serveur ;
 * ce composant est purement de présentation, ce qui le rend facilement
 * réutilisable pour d'autres écrans d'alerte à l'avenir.
 */
export class AlertsPanel extends Component {
    static template = "stock_kpi_analytics.AlertsPanel";
    static props = {
        ruptures: Array,
        surstocks: Array,
        onOrderRuptures: { type: Function, optional: true },
        onManageSurstocks: { type: Function, optional: true },
    };

    setup() {
        this.state = useState({ activeTab: "ruptures" });
    }

    switchTab(tab) {
        this.state.activeTab = tab;
    }
}