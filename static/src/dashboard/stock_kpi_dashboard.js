/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, useState } from "@odoo/owl";
import { KpiCard } from "../components/kpi_card/kpi_card";
import { AlertsPanel } from "../components/alerts_panel/alerts_panel";

export class StockKpiDashboard extends Component {
    static template = "stock_kpi_analytics.Dashboard";
    static components = { KpiCard, AlertsPanel };
    static props = ["*"];

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.state = useState({
            loading: true,
            warehouses: [],
            categories: [],
            warehouseId: false,
            categoryId: false,
            kpi: {
                total_value: 0,
                total_articles: 0,
                rupture_count: 0,
                surstock_count: 0,
                currency_symbol: "",
            },
            breakdown: [],
            alerts: { ruptures: [], surstocks: [] },
        });

        onWillStart(async () => {
            await this._loadFilters();
            await this._loadDashboard();
        });
    }

    async _loadFilters() {
        const [warehouses, categories] = await Promise.all([
            this.orm.searchRead("stock.warehouse", [], ["id", "name"]),
            this.orm.searchRead("product.category", [], ["id", "display_name"]),
        ]);
        this.state.warehouses = warehouses;
        this.state.categories = categories;
    }

    async _loadDashboard() {
        this.state.loading = true;
        const data = await this.orm.call("stock.kpi.service", "get_dashboard_data", [], {
            warehouse_id: this.state.warehouseId || false,
            category_id: this.state.categoryId || false,
        });
        this.state.kpi = data.kpi;
        this.state.breakdown = data.breakdown;
        this.state.alerts = data.alerts;
        this.state.loading = false;
    }

    onWarehouseChange(ev) {
        this.state.warehouseId = ev.target.value ? parseInt(ev.target.value) : false;
        this._loadDashboard();
    }

    onCategoryChange(ev) {
        this.state.categoryId = ev.target.value ? parseInt(ev.target.value) : false;
        this._loadDashboard();
    }

    onRefresh() {
        this._loadDashboard();
    }

    onExportExcel() {
        const params = new URLSearchParams({
            warehouse_id: this.state.warehouseId || "",
            category_id: this.state.categoryId || "",
            date: new Date().toISOString().slice(0, 10),
        });
        window.open(`/stock_kpi_analytics/export_excel?${params.toString()}`, "_self");
    }

    openReportWizard() {
        this.action.doAction("stock_kpi_analytics.action_stock_report_wizard");
    }

    onOrderRuptures() {
        this._openProductList(this.state.alerts.ruptures, "Articles en rupture");
    }

    onManageSurstocks() {
        this._openProductList(this.state.alerts.surstocks, "Articles en surstock");
    }

    _openProductList(lines, title) {
        const productIds = lines.map((l) => l.product_id);
        this.action.doAction({
            type: "ir.actions.act_window",
            name: title,
            res_model: "product.product",
            views: [[false, "list"], [false, "form"]],
            domain: [["id", "in", productIds]],
            target: "current",
        });
    }

    get maxBreakdownValue() {
        if (!this.state.breakdown.length) return 1;
        return Math.max(...this.state.breakdown.map((b) => b.value));
    }

    barHeight(value) {
        const max = this.maxBreakdownValue || 1;
        return Math.round((value / max) * 100);
    }

    formatNumber(value) {
        return new Intl.NumberFormat("fr-FR").format(Math.round(value || 0));
    }
}

registry.category("actions").add("stock_kpi_dashboard", StockKpiDashboard);