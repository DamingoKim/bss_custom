/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class CrmSalesKpiDashboard extends Component {
    setup() {
        this.orm = useService("orm");

        this.state = useState({
            kpis: [],
            totalRevenue: 0,
            totalLeads: 0,
            totalWon: 0,
            avgResponseTime: 0,
            periodLabel: "All Generated KPI Records",
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    async loadDashboardData() {
        const records = await this.orm.searchRead(
            "crm.sales.kpi",
            [],
            [
                "ranking",
                "salesperson_id",
                "leads_handled",
                "opportunities_won",
                "revenue_achieved",
                "activities_completed",
                "average_response_time",
                "kpi_score",
            ],
            {
                order: "kpi_score desc",
            }
        );

        const groupedBySalesperson = {};

        records.forEach((record) => {
            const salespersonId = record.salesperson_id ? record.salesperson_id[0] : 0;
            const salespersonName = record.salesperson_id ? record.salesperson_id[1] : "No Salesperson";
            const key = String(salespersonId);

            if (!groupedBySalesperson[key]) {
                groupedBySalesperson[key] = {
                    ranking: 0,
                    salesperson_id: [salespersonId, salespersonName],
                    leads_handled: 0,
                    opportunities_won: 0,
                    revenue_achieved: 0,
                    activities_completed: 0,
                    average_response_time: 0,
                    kpi_score: 0,
                    response_time_total: 0,
                    response_time_count: 0,
                };
            }

            groupedBySalesperson[key].leads_handled += record.leads_handled || 0;
            groupedBySalesperson[key].opportunities_won += record.opportunities_won || 0;
            groupedBySalesperson[key].revenue_achieved += record.revenue_achieved || 0;
            groupedBySalesperson[key].activities_completed += record.activities_completed || 0;
            groupedBySalesperson[key].kpi_score += record.kpi_score || 0;

            if (record.average_response_time) {
                groupedBySalesperson[key].response_time_total += record.average_response_time;
                groupedBySalesperson[key].response_time_count += 1;
            }
        });

        const kpis = Object.values(groupedBySalesperson).map((kpi) => {
            kpi.average_response_time = kpi.response_time_count
                ? kpi.response_time_total / kpi.response_time_count
                : 0;

            delete kpi.response_time_total;
            delete kpi.response_time_count;

            return kpi;
        });

        kpis.sort((a, b) => b.kpi_score - a.kpi_score);

        const colors = this.getPieColors();

        kpis.forEach((kpi, index) => {
            kpi.ranking = index + 1;
            kpi.pieColor = colors[index % colors.length];
        });

        const totalRevenue = kpis.reduce((sum, kpi) => sum + (kpi.revenue_achieved || 0), 0);
        const totalLeads = kpis.reduce((sum, kpi) => sum + (kpi.leads_handled || 0), 0);
        const totalWon = kpis.reduce((sum, kpi) => sum + (kpi.opportunities_won || 0), 0);

        const responseValues = kpis
            .map((kpi) => kpi.average_response_time || 0)
            .filter((value) => value > 0);

        const avgResponseTime = responseValues.length
            ? responseValues.reduce((sum, value) => sum + value, 0) / responseValues.length
            : 0;

        this.state.kpis = kpis;
        this.state.totalRevenue = totalRevenue;
        this.state.totalLeads = totalLeads;
        this.state.totalWon = totalWon;
        this.state.avgResponseTime = avgResponseTime;
        this.state.periodLabel = "All Generated KPI Records";
    }

    getSalespersonName(kpi) {
        return kpi.salesperson_id ? kpi.salesperson_id[1] : "No Salesperson";
    }

    getRevenueShare(kpi) {
        if (!this.state.totalRevenue) {
            return 0;
        }
        return Math.round((kpi.revenue_achieved / this.state.totalRevenue) * 100);
    }

    getMaxResponseTime() {
        const values = this.state.kpis.map((kpi) => kpi.average_response_time || 0);
        return Math.max(...values, 1);
    }

    getResponseBarWidth(kpi) {
        const maxValue = this.getMaxResponseTime();
        const value = kpi.average_response_time || 0;
        return Math.round((value / maxValue) * 100);
    }

    getPieStyle() {
        if (!this.state.totalRevenue || !this.state.kpis.length) {
            return "";
        }

        const colors = this.getPieColors();

        let current = 0;
        const slices = [];

        this.state.kpis.forEach((kpi, index) => {
            const value = kpi.revenue_achieved || 0;
            const percentage = (value / this.state.totalRevenue) * 100;
            const next = current + percentage;
            const color = kpi.pieColor || colors[index % colors.length];

            slices.push(`${color} ${current}% ${next}%`);
            current = next;
        });

        return `background: conic-gradient(${slices.join(", ")});`;
    }

    getPieColors() {
        return [
            "#4e79a7",
            "#f28e2b",
            "#e15759",
            "#76b7b2",
            "#59a14f",
            "#edc949",
            "#af7aa1",
            "#ff9da7",
        ];
    }
}

CrmSalesKpiDashboard.template = "crm_sales_kpi.Dashboard";

registry.category("actions").add("crm_sales_kpi.dashboard", CrmSalesKpiDashboard);