import { useJson, LoadGate } from "./pages/Shared.jsx";
import { tr } from "./i18n.jsx";

const SERIES = [["2377", "MSI", "var(--c-2377)"], ["2357", "ASUS", "var(--c-2357)"], ["2376", "GIGABYTE", "var(--c-2376)"]];

export default function RevenueChart() {
  const state = useJson("monthly_revenue_history.json");
  return (
    <LoadGate state={state}>
      {(rows) => {
        const periods = [...new Set(rows.map((r) => r.period))].sort().slice(-12);
        const max = Math.max(...rows.map((r) => r.revenue || 0)) || 1;
        const group = 600 / periods.length;
        const bar = Math.min(34, group / 4);
        return (
          <div className="chart-card">
            <p>{tr("單位：新台幣億元", "Unit: NT$100 million")}</p>
            <div className="chart-scroll">
              <svg viewBox="0 0 620 250" className="line-chart" role="img" aria-label={tr("月營收比較", "Monthly revenue comparison")}>
                {periods.map((period, i) => (
                  <g key={period}>
                    {SERIES.map(([code, name, color], j) => {
                      const value = rows.find((r) => r.company_code === code && r.period === period)?.revenue;
                      if (value == null) return null;
                      const h = (value / max) * 195;
                      const x = 10 + i * group + group / 2 + (j - 1.5) * bar;
                      const label = (value / 100000).toFixed(0);
                      return (
                        <g key={code}>
                          <rect x={x} y={220 - h} width={bar - 2} height={h} fill={color}>
                            <title>{`${name} ${period}: ${label}`}</title>
                          </rect>
                          {periods.length <= 6 && (
                            <text x={x + bar / 2 - 1} y={214 - h} textAnchor="middle" className="chart-axis-text">{label}</text>
                          )}
                        </g>
                      );
                    })}
                    <text x={10 + i * group + group / 2} y="240" textAnchor="middle" className="chart-axis-text">{period}</text>
                  </g>
                ))}
              </svg>
            </div>
            <div className="chart-legend">
              {SERIES.map(([code, name, color]) => (
                <span key={code}><span style={{ color }}>■</span> {name}</span>
              ))}
            </div>
          </div>
        );
      }}
    </LoadGate>
  );
}
