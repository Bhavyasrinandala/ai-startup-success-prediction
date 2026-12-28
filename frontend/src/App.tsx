import { useCallback, useEffect, useState } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { AnalyzeStartupPage } from "./pages/AnalyzeStartupPage";
import { HomeDashboard } from "./pages/HomeDashboard";
import {
  AboutPage,
  CompetitorPage,
  FinancialPage,
  HistoryPage,
  MarketPage,
  PredictionPage,
  RecommendationsPage,
  ReportsPage,
  RiskPage,
  SwotPage,
} from "./pages/ModulePages";
import { ResultsDashboard } from "./pages/ResultsDashboard";
import { fetchHealth, fetchHistory } from "./services/api";
import { HealthStatus, HistoryItem, ValidationResult } from "./types/startup";

export function App() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [latestResult, setLatestResult] = useState<ValidationResult | null>(null);
  const [darkMode, setDarkMode] = useState(false);

  const loadMeta = useCallback(() => {
    fetchHealth().then(setHealth).catch(() => setHealth(null));
    fetchHistory().then(setHistory).catch(() => setHistory([]));
  }, []);

  useEffect(() => {
    loadMeta();
  }, [loadMeta]);

  const handleAnalysisComplete = (res: ValidationResult) => {
    setLatestResult(res);
    loadMeta();
  };

  return (
    <BrowserRouter>
      <Layout
        health={health}
        darkMode={darkMode}
        onToggleDarkMode={() => setDarkMode((prev) => !prev)}
      >
        <Routes>
          <Route
            path="/"
            element={<HomeDashboard health={health} latestResult={latestResult} history={history} />}
          />
          <Route
            path="/analyze"
            element={<AnalyzeStartupPage onAnalysisComplete={handleAnalysisComplete} />}
          />
          <Route path="/results" element={<ResultsDashboard result={latestResult} />} />
          <Route path="/prediction" element={<PredictionPage result={latestResult} />} />
          <Route path="/market" element={<MarketPage result={latestResult} />} />
          <Route path="/financials" element={<FinancialPage result={latestResult} />} />
          <Route path="/risks" element={<RiskPage result={latestResult} />} />
          <Route path="/competitors" element={<CompetitorPage result={latestResult} />} />
          <Route path="/swot" element={<SwotPage result={latestResult} />} />
          <Route path="/recommendations" element={<RecommendationsPage result={latestResult} />} />
          <Route
            path="/history"
            element={
              <HistoryPage
                history={history}
                onLoadResult={(res) => setLatestResult(res)}
                onRefresh={loadMeta}
              />
            }
          />
          <Route path="/reports" element={<ReportsPage history={history} />} />
          <Route path="/about" element={<AboutPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
