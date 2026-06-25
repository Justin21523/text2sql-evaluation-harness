# Frontend Guide

## React route map
`/`, `/runner`, `/schema`, `/prompts`, `/safety`, `/results`, `/ablation`, `/bad-cases`, `/taxonomy`, `/reports`, `/observability`, `/metrics`.

The executive dashboard direction prioritizes high-level cards, comparison charts, and download/report actions, with detailed diagnostics in drawers and JSON previews.

## Component hierarchy
`AppShell` contains `Sidebar`, `Header`, and routed pages. Pages compose catalog, prompt, SQL, experiment, chart, and bad case components.

## Dark analytics UI
The UI defaults to an Agentic BI Terminal dark theme. Shared classes in `globals.css` define panels, cards, inputs, buttons, tables, and code blocks so pages avoid one-off light theme styling.

## Visualization design
Advanced charts use Apache ECharts through a shared wrapper. Evaluation Results shows run radar, latency histogram, error treemap, prediction scatter, and grouped accuracy. Ablation Dashboard shows model x prompt x retrieval heatmaps and accuracy/latency scatter. Dataset and Bad Case pages use pie, treemap, and bar charts for diagnostic summaries.

Charts are diagnostic entry points, not only static visuals. Evaluation Results stores filters in URL search params, treemap clicks filter predictions, scatter clicks open prediction detail, and grouped accuracy charts deep-link to Bad Case Replay filters.

## Analysis pages
Error Taxonomy Dashboard shows heatmaps for error type by difficulty, tag, and retrieval strategy, plus semantic error and failed schema summaries. Report Builder can generate HTML, Markdown, or ZIP report packages from selected runs. Model Observability shows adapter latency, generation error, SQL extraction failure, timeout, token, and cost summaries.

## Bundle strategy
Routes are lazy-loaded so each page ships as a separate chunk. ECharts is loaded through `echarts/core` with only the required chart types registered, and Vite manual chunks isolate API, React Query, and visualization vendor code. Run `make frontend-build && make frontend-size` to enforce the default 700 KB per-chunk budget.

## i18n design
The default locale is `zh-TW`; `en-US` is supported. Locale files contain all required UI strings and selection is saved in localStorage.

## API client design
Axios uses `VITE_API_BASE_URL` and targets `/api/v1`. TanStack Query hooks manage loading, error, polling, and cache invalidation.

## SQL editor design
The initial SQL editor is a controlled textarea so validation, copy, diff, and tests stay lightweight. Monaco can be swapped later.

## Testing strategy
Vitest and React Testing Library cover i18n resources, locale switching, SQL validation UI, benchmark run form, bad case replay, chart wrapper rendering, and error states.
