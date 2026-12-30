# Changelog — StartupIQ

## [StartupIQ 1.1.0] — 2026-12-30
Built on local branch `startupiq` from upstream `Bhavyasrinandala/ai-startup-success-prediction` (`1850500`).

### Fixed
- **SWOT Weaknesses gap (`services/swot_analysis.py`):** Added checks for negative monthly cash flow, unclosed funding gaps, and developing business leadership ratings so financially burning startups no longer display blank Weaknesses cards.
- **Nested parentheses UI bug (`ResultsDashboard.tsx`):** Replaced `AI Idea Evaluation ({source_label})` with a clean header and badge pill.
- **Empty-state rendering (`ResultsDashboard.tsx`, `ModulePages.tsx`):** Added clear empty-state messages for empty SWOT quadrants and empty Recommendation action horizons.
- **History action error handling (`ModulePages.tsx`):** Wrapped `View` and `Delete` actions in `try/catch` with inline error feedback.

### Improved / Added
- **StartupIQ Brand & UI Polish (`index.html`, `Layout.tsx`, `HomeDashboard.tsx`, `AboutPage`):**
  - Concise **StartupIQ** identity with geometric `TrendingUp` mark and `Lightbulb` icon (replacing generic `Sparkles`).
  - Solid executive deep-navy overview card replacing heavy gradient hero banner.
  - Added **Recent Evaluations** preview table on the Home Dashboard.
  - Added live **Search filter** (`startup`, `industry`, `stage`) on Evaluation History.
  - Added **USD currency formatting** on Financial chart Y-axis and tooltips.
  - Improved **Risk chart** X-axis readability with shortened, angled labels.
  - Preserved clear upstream attribution to `Bhavyasrinandala/ai-startup-success-prediction` on `/about` and `README.md`.

### Documentation
- Added `INSTALLATION_GUIDE.md`, `COMPLETE_PROJECT_GUIDE.md`, `PROJECT_ARCHITECTURE.md`, `API_DOCUMENTATION.md`, `DATABASE_GUIDE.md`, `MACHINE_LEARNING_GUIDE.md`, `FRONTEND_GUIDE.md`, `CUSTOMIZATION_GUIDE.md`, `TESTING_REPORT.md`, and `CHANGELOG.md`.
- Updated `README.md` with accurate metrics, port-8001 guidance, and attribution.
