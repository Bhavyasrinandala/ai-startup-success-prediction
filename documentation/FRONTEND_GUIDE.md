# Frontend Guide

## Tech Stack (`frontend/package.json`)
- **Framework:** React 19 + TypeScript 5.7
- **Build Tool:** Vite 6.4 (production build verified: `tsc -b && vite build`)
- **Styling:** Tailwind CSS 3.4 + PostCSS + Autoprefixer
- **Routing:** React Router DOM 7.2
- **Charts:** Recharts 2.15
- **Icons:** Lucide React 0.475

## Key Source Files
| File | Responsibility |
| :--- | :--- |
| `src/main.tsx` | React root mount. |
| `src/App.tsx` | Router setup, global state (`health`, `history`, `latestResult`, `darkMode`), metadata loading. |
| `src/services/api.ts` | Typed `fetch` wrappers for all FastAPI endpoints. Uses `import.meta.env.VITE_API_BASE_URL || "/api"`. |
| `src/types/startup.ts` | TypeScript interfaces matching the backend Pydantic & JSON response schemas. |
| `src/components/Layout.tsx` | Sidebar navigation, top header, dark-mode toggle, and backend health status badge. |
| `src/components/SummaryCards.tsx` | Reusable KPI summary cards. |
| `src/components/ChartsPanel.tsx` | Recharts visualizations (SHAP, financial projections, risks, model comparison). |
| `src/pages/HomeDashboard.tsx` | Landing overview showing live backend/ML status, quick actions, and recent analyses. |
| `src/pages/AnalyzeStartupPage.tsx` | Multi-section Sections A–F startup validation form with client validation & submit flow. |
| `src/pages/ResultsDashboard.tsx` | Unified executive summary after running an analysis. |
| `src/pages/ModulePages.tsx` | Dedicated views for Prediction/SHAP, Market, Financials, Risks, Competitors, SWOT, Recommendations, History, Reports, and About. |

## API Proxy & Backend Connection (`vite.config.ts`)
By default, Vite proxies `/api/*` → `http://127.0.0.1:8000/*` (stripping `/api`).
```ts
proxy: {
  "/api": {
    target: "http://127.0.0.1:8000",
    changeOrigin: true,
    rewrite: (path) => path.replace(/^\/api/, ""),
  },
}
```
If your backend runs on a different port (e.g. `8001`), pass the environment variable when starting Vite:
```powershell
$env:VITE_API_BASE_URL='http://127.0.0.1:8001'
npm.cmd --prefix frontend run dev
```

## Production Build
```powershell
npm.cmd --prefix frontend run build
```
Outputs compiled static assets to `frontend/dist/`. Note: Vite prints a non-blocking chunk-size warning (`index-*.js` ~778 kB) because Recharts is bundled into the main chunk; code-splitting with `React.lazy` or `manualChunks` can reduce it when customizing.
