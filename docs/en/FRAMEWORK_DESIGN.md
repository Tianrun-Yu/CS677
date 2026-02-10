# CALMB Framework Design Document

## Architecture Overview

CALMB (CLI Agent Long-Term Memory Benchmark) is a modular, extensible evaluation framework for testing the long-term memory capabilities of command-line AI agents.

```
┌─────────────────────────────────────────────────────────────┐
│                     CALMB Framework                         │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
   ┌────▼────┐          ┌────▼────┐          ┌────▼────┐
   │ Agents  │          │  Tasks  │          │Evaluators│
   └────┬────┘          └────┬────┘          └────┬────┘
        │                    │                     │
        │                    │                     │
   ┌────▼──────────┐    ┌───▼──────────┐    ┌────▼──────────┐
   │ Claude Code   │    │ C1: Code QA  │    │ QA Evaluator  │
   │ Cursor        │    │ C2: Summary  │    │ Sum Evaluator │
   │ OpenClaw      │    │ C3: Tool Mem │    │ Tool Evaluator│
   │ ...           │    │ C4: Preference│   │ ...           │
   └───────────────┘    │ C5: Adversarial│  └───────────────┘
                        │ E1-E5 (Extended)│
                        └─────────────────┘
                              │
                        ┌─────▼─────┐
                        │ Datasets  │
                        └───────────┘
```

## Core Components

### 1. Agent Adapter Layer

**Responsibility**: Unify interfaces for different CLI Agents

**Core Interface**: `BaseAgent`

```python
class BaseAgent(ABC):
    @abstractmethod
    def execute(prompt: str, context: ConversationContext) -> AgentResponse
    @abstractmethod
    def get_context() -> Dict[str, Any]
    @abstractmethod
    def reset()
```

**Design Principles**:
- **Unified Abstraction**: All Agents are called through the same interface
- **Flexible Configuration**: Manage Agent parameters through YAML config files
- **Error Handling**: Unified exception handling and timeout mechanisms
- **Metadata Collection**: Record performance metrics like latency, token usage, etc.

### 2. Task Layer

**Responsibility**: Define the structure and behavior of evaluation tasks

**Core Interface**: `BaseTask`

```python
class BaseTask(ABC):
    @abstractmethod
    def load_test_cases(dataset_path: str) -> List[TestCase]
    @abstractmethod
    def format_prompt(question: Question, context: Dict) -> str
    @abstractmethod
    def get_evaluator() -> BaseEvaluator
```

**Data Structures**:
- `Question`: A single question
- `TestCase`: Complete test case containing project context and question list
- `TaskTier`: Core or Extended tier

**Design Principles**:
- **Independence**: Each task is an independent module
- **Reusability**: Prompt formatting can be overridden by subclasses
- **Standardization**: Unified data format (JSON)

### 3. Evaluator Layer

**Responsibility**: Evaluate the quality of Agent responses

**Core Interface**: `BaseEvaluator`

```python
class BaseEvaluator(ABC):
    @abstractmethod
    def evaluate_single(question_id, predicted_answer, ground_truth) -> EvaluationResult
    @abstractmethod
    def evaluate_batch(predictions, ground_truths) -> TaskEvaluationResult
```

**Evaluation Metrics**:
- **Basic Metrics**: Accuracy, F1 Score
- **QA Specific**: Exact Match, String Similarity
- **Summary Specific**: FactScore, ROUGE, Causal Accuracy
- **Custom Metrics**: Extensible based on task requirements

**Design Principles**:
- **Composable**: Multiple metrics can be combined
- **Explainable**: Provide detailed evaluation explanations
- **Extensible**: Support adding new evaluation metrics

### 4. Dataset Layer

**Responsibility**: Provide standardized test data

**Format**: JSON

**Structure**:
```json
{
  "test_cases": [
    {
      "case_id": "...",
      "project_path": "...",
      "session_history": [...],
      "questions": [...]
    }
  ]
}
```

**Design Principles**:
- **Version Control**: Datasets include version numbers
- **Human Annotation**: Support multiple acceptable answers
- **Rich Metadata**: Include difficulty, type, and other information

## Data Flow

### Complete Evaluation Process

```
1. User runs command
   python scripts/run_test.py --agent claude_code --task c1_qa

2. TestRunner initialization
   - Load config files (configs/*.yaml)
   - Create Agent instance (agents/claude_code/claude_code.py)
   - Create Task instance (tasks/c1_qa.py)

3. Task loads dataset
   - Read datasets/c1_qa.json
   - Parse into TestCase object list

4. For each question:
   a. Task.format_prompt(question) → Generate prompt
   b. Agent.execute(prompt, context) → Get Agent response
   c. Record prediction result

5. Batch evaluation
   - Task.get_evaluator() → Get evaluator
   - Evaluator.evaluate_batch(predictions, ground_truths) → Evaluate
   - Generate TaskEvaluationResult

6. Output results
   - Print to console
   - Save as JSON (results/*.json)
   - (Optional) Generate HTML report
```

### Concurrency and Performance

- **Batch Execution**: Support batch sending questions to Agent (if Agent supports)
- **Result Caching**: Evaluation results can be cached and reused
- **Incremental Testing**: Support running only partial questions (`--max-questions`)

## Extension Points

### 1. Adding New Agents

**Steps**:
1. Create `agents/your_agent.py`, inheriting from `BaseAgent`
2. Add configuration in `configs/agents.yaml`
3. Register in `scripts/run_test.py`

**Flexibility**:
- Agents can have custom configuration items
- Agents can optionally implement advanced features (session saving, batch execution, etc.)

### 2. Adding New Tasks

**Steps**:
1. Create `tasks/your_task.py`, inheriting from `BaseTask`
2. Create `evaluators/your_evaluator.py`, inheriting from `BaseEvaluator`
3. Prepare dataset `datasets/your_task.json`
4. Register in `scripts/run_test.py`

**Flexibility**:
- Tasks can define their own question types
- Tasks can customize prompt formats
- Evaluators can use multiple evaluation metrics

### 3. Adding New Evaluation Metrics

**Steps**:
1. Implement metric functions in `evaluators/metrics.py`
2. Call in the corresponding Evaluator

**Built-in Metrics**:
- `compute_f1(pred, gt)` - F1 score
- `compute_rouge(summary, reference)` - ROUGE score
- `compute_fact_score(summary, facts)` - FactScore

## Configuration System

### Two-tier Configuration

1. **Agent Configuration** (`configs/agents.yaml`)
   - Command, timeout, working directory, etc.
   - Special parameters for each Agent

2. **Task Configuration** (`configs/tasks.yaml`)
   - Task name, description, tier
   - Evaluation thresholds, etc.

### Environment Variable Support

Config files support environment variables:

```yaml
claude_code:
  api_key: "${CLAUDE_API_KEY}"
```

## Result Format

### JSON Result File

```json
{
  "task_id": "c1_qa",
  "timestamp": "2026-02-09T14:30:22Z",
  "total_questions": 100,
  "overall_metrics": {
    "accuracy": 0.82,
    "f1": 0.78,
    "exact_match": 0.65
  },
  "breakdown_by_type": {
    "single_hop": {"accuracy": 0.95, "f1": 0.93},
    "multi_hop": {"accuracy": 0.72, "f1": 0.68},
    ...
  },
  "results": [
    {
      "question_id": "q1",
      "correct": true,
      "score": 0.95,
      "predicted_answer": "...",
      "ground_truth": "...",
      "metrics": {...},
      "explanation": "..."
    },
    ...
  ]
}
```

### Visualization (Future)

- HTML reports (tables, charts)
- Cross-Agent comparisons
- Performance trend analysis

## Testing and Quality Assurance

### Unit Tests

Each module should have corresponding unit tests:

```
tests/
├── test_agents/
│   ├── test_base_agent.py
│   └── test_claude_code_agent.py
├── test_tasks/
│   ├── test_base_task.py
│   └── test_c1_qa_task.py
└── test_evaluators/
    ├── test_base_evaluator.py
    └── test_qa_evaluator.py
```

### Integration Tests

End-to-end testing:

```bash
pytest tests/integration/test_full_pipeline.py
```

### Code Quality

- **Linting**: `flake8`
- **Type Checking**: `mypy`
- **Formatting**: `black`

## Best Practices

### 1. Agent Development

- ✅ Detailed error messages
- ✅ Timeout protection
- ✅ Logging (optional)
- ✅ Graceful degradation

### 2. Task Development

- ✅ Standardized data format
- ✅ Clear prompt templates
- ✅ Rich metadata

### 3. Evaluator Development

- ✅ Multiple evaluation metrics
- ✅ Explainable scoring
- ✅ Results breakdown by type

### 4. Dataset Creation

- ✅ Diverse question types
- ✅ Difficulty grading
- ✅ Human annotation validation

## Performance Optimization

### Caching Strategies

- Agent response caching (for debugging)
- Evaluation result caching

### Parallelization

- Multiple questions can be tested in parallel (if Agent supports)
- Multiple Tasks can run in parallel

### Incremental Testing

```bash
# Only run first 10 questions
python scripts/run_test.py --max-questions 10

# Only run specific question types
# (needs filtering in the dataset)
```

## Future Extensions

### 1. Real-time Agent Support

Support Agents that require continuous running (like OpenClaw Gateway)

### 2. Distributed Testing

Run tests in parallel across multiple machines

### 3. Automated Data Generation

Use LLMs to generate test cases

### 4. Interactive UI

Web interface to browse results and manage tests

---

## Appendix: Key Class Diagram

```
BaseAgent
├── execute(prompt, context) → AgentResponse
├── get_context() → Dict
├── reset()
└── supports_multi_channel() → bool

BaseTask
├── load_test_cases(path) → List[TestCase]
├── format_prompt(question) → str
├── get_evaluator() → BaseEvaluator
└── get_question_types() → List[str]

BaseEvaluator
├── evaluate_single(...) → EvaluationResult
├── evaluate_batch(...) → TaskEvaluationResult
└── compute_metrics(results) → Dict[str, float]
```

---

Questions? Check the source code or submit an Issue.
