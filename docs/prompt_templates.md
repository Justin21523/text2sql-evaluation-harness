# Prompt Templates

## 中文
- Zero-shot：只提供問題，適合測試模型基礎能力，但 schema linking 風險高。
- Schema-only：提供資料表與欄位名稱，是 baseline。
- Schema + descriptions：加入表與欄位描述，改善語意對齊，但 prompt 較長。
- Schema + sample rows：加入少量樣本值，有助於值對齊，但可能增加資料外洩風險。
- Few-shot：加入相關例子，有助於格式穩定，但可能造成範例偏誤。

## English
- Zero-shot: question only; useful for baseline model ability but weak for schema linking.
- Schema-only: table and column names; default baseline.
- Schema + descriptions: adds semantic descriptions with longer prompts.
- Schema + sample rows: helps value grounding but may increase leakage risk.
- Few-shot: stabilizes output format but can bias predictions.
