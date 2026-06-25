from pydantic import BaseModel, Field


class SqlValidationRequest(BaseModel):
    sql: str
    database_id: str


class SqlValidationResponse(BaseModel):
    valid: bool
    status: str
    errors: list[str]
    blocked_rules: list[str]


class PromptRenderRequest(BaseModel):
    template_id: str
    question: str
    database_id: str


class EvaluationRunRequest(BaseModel):
    benchmark_id: str = "sample"
    template_id: str = "schema_only"
    schema_retrieval_strategy: str = "keyword"
    generation_adapter: str = "mock"
    limit: int = Field(default=20, ge=1, le=500)
    self_correction: bool = False


class AblationRunRequest(BaseModel):
    benchmark_id: str = "sample"
    template_ids: list[str] = ["schema_only"]
    schema_retrieval_strategies: list[str] = ["keyword", "table_keyword", "column_keyword", "mock_embedding"]
    generation_adapter: str = "mock"
    limit: int = Field(default=20, ge=1, le=500)
    self_correction: bool = False


class ExperimentMatrixRequest(BaseModel):
    benchmark_ids: list[str] = ["sample"]
    template_ids: list[str] = ["schema_only"]
    schema_retrieval_strategies: list[str] = ["keyword"]
    generation_adapters: list[str] = ["mock"]
    limit: int = Field(default=20, ge=1, le=500)
    self_correction: bool = False


class PromptTemplateUpsertRequest(BaseModel):
    template_id: str
    name: str
    description: str = ""
    template_text: str
    config: dict = {}


class PromptDuplicateRequest(BaseModel):
    new_template_id: str | None = None


class BadCaseReviewRequest(BaseModel):
    review_status: str
    notes: str = ""
    root_cause: str = ""


class BadCaseRegressionRequest(BaseModel):
    is_regression: bool = True
    regression_suite_id: str = ""


class ReportBuildRequest(BaseModel):
    run_ids: list[str]
    chart_ids: list[str] = []
    include_sections: list[str] = ["executive_summary", "bad_cases", "config"]
    format: str = "html"


class RunAnnotationRequest(BaseModel):
    annotation: str = ""


class RegressionSuiteCreateRequest(BaseModel):
    name: str
    description: str = ""
    benchmark_id: str = "sample"
    case_ids: list[str] = []
    filters: dict = {}


class RegressionSuiteRunRequest(BaseModel):
    template_id: str = "schema_only"
    schema_retrieval_strategy: str = "keyword"
    generation_adapter: str = "mock"
    self_correction: bool = False
