name: "Script Generation Pipeline: Core AI-Powered Sales Script Creation"
description: |

## Purpose
Build the core script generation pipeline that creates personalized, high-quality sales scripts for luxury retail (Gucci) using AI orchestration, multi-model intelligence, and context engineering principles.

## Core Principles
1. **Context is King**: Include ALL necessary documentation, examples, and caveats
2. **Validation Loops**: Provide executable tests/lints the AI can run and fix
3. **Information Dense**: Use keywords and patterns from the codebase
4. **Progressive Success**: Start simple, validate, then enhance

---

## Goal
Create a production-ready script generation system where users can generate personalized sales scripts via Streamlit interface, with the AI orchestrating multiple agents to create high-quality, contextually relevant content that meets luxury brand standards.

## Why
- **Business value**: Automates high-quality sales script creation for luxury retail
- **Integration**: Demonstrates advanced AI orchestration and multi-agent patterns
- **Problems solved**: Reduces manual script writing time while maintaining quality standards

## What
A Streamlit-based application where:
- Users select customer segments, product categories, tone, and length
- AI orchestrates multiple agents for script generation
- System generates 5 different script options with quality evaluation
- Users can select, compare, and provide feedback on scripts
- System learns from feedback for continuous improvement

### Success Criteria
- [ ] Script generation pipeline successfully creates 5 script options
- [ ] Quality evaluation system scores scripts across 5 dimensions
- [ ] Multi-agent orchestration coordinates generation and evaluation
- [ ] Streamlit interface provides intuitive user experience
- [ ] All tests pass and code meets quality standards
- [ ] Performance targets are met (<5 seconds generation time)

## All Needed Context

### Documentation & References
```yaml
# MUST READ - Include these in your context window
- url: https://ollama.ai/docs
  why: Core Ollama API documentation for local LLM integration
  
- url: https://qdrant.tech/documentation/
  why: Qdrant vector database integration for RAG and similarity search
  
- url: https://docs.streamlit.io/
  why: Streamlit frontend implementation patterns
  
- url: https://docs.pydantic.dev/
  why: Data validation and serialization patterns
  
- file: examples/agent_basic.py
  why: Pattern for agent creation, Ollama integration, and tool registration
  
- file: examples/service_base.py
  why: Base service class patterns and common functionality
  
- file: examples/streamlit_basic.py
  why: Streamlit app structure and component patterns
  
- file: examples/pydantic_models.py
  why: Pydantic model patterns and validation approaches
```

### Current Codebase tree
```bash
luxury-sales-agent/
├── examples/
│   ├── README.md
│   ├── agent_basic.py
│   ├── service_base.py
│   ├── streamlit_basic.py
│   └── pydantic_models.py
├── PRPs/
│   ├── README.md
│   └── script_generation_prp.md
├── models/
│   └── schemas.py
├── services/
│   └── ollama_service.py
├── agents/
│   └── __init__.py
├── frontend/
│   └── __init__.py
├── utils/
│   └── __init__.py
├── tests/
│   └── __init__.py
├── data/
│   └── __init__.py
├── INITIAL.md
├── CURSOR.md
├── PLANNING.md
├── TASK.md
├── README.md
└── requirements.txt
```

### Desired Codebase tree with files to be added
```bash
luxury-sales-agent/
├── examples/
│   ├── README.md
│   ├── agent_basic.py
│   ├── service_base.py
│   ├── streamlit_basic.py
│   ├── pydantic_models.py
│   ├── ollama_integration.py
│   ├── vector_search.py
│   └── testing_patterns.py
├── PRPs/
│   ├── README.md
│   └── script_generation_prp.md
├── models/
│   ├── __init__.py
│   ├── schemas.py
│   ├── customer.py
│   ├── script.py
│   └── quality.py
├── services/
│   ├── __init__.py
│   ├── ollama_service.py
│   ├── ai_orchestration_service.py
│   ├── quality_evaluation_service.py
│   ├── vector_search_service.py
│   └── script_examples_service.py
├── agents/
│   ├── __init__.py
│   ├── script_writer_agent.py
│   ├── quality_evaluator_agent.py
│   ├── customer_analyst_agent.py
│   └── brand_guardian_agent.py
├── frontend/
│   ├── __init__.py
│   ├── streamlit_app.py
│   └── components/
│       ├── __init__.py
│       ├── script_generator.py
│       ├── quality_dashboard.py
│       └── script_comparison.py
├── utils/
│   ├── __init__.py
│   ├── config.py
│   ├── embeddings.py
│   └── validation.py
├── tests/
│   ├── __init__.py
│   ├── test_agents/
│   ├── test_services/
│   └── test_integration/
├── data/
│   ├── customer_profiles.yaml
│   ├── script_examples.yaml
│   └── grounding_documents.yaml
├── config/
│   ├── __init__.py
│   └── settings.py
├── INITIAL.md
├── CURSOR.md
├── PLANNING.md
├── TASK.md
├── README.md
└── requirements.txt
```

## Implementation Plan

### Phase 1: Core Infrastructure (Foundation)
1. **Create missing model files**
   - `models/customer.py`: Customer profile models
   - `models/script.py`: Script data models  
   - `models/quality.py`: Quality metrics models

2. **Create missing service files**
   - `services/ai_orchestration_service.py`: Master AI coordinator
   - `services/quality_evaluation_service.py`: Quality assessment
   - `services/vector_search_service.py`: Vector search and RAG
   - `services/script_examples_service.py`: Example management

3. **Create missing agent files**
   - `agents/script_writer_agent.py`: Main script generation agent
   - `agents/quality_evaluator_agent.py`: Quality assessment agent
   - `agents/customer_analyst_agent.py`: Customer analysis agent
   - `agents/brand_guardian_agent.py`: Brand compliance agent

4. **Create missing utility files**
   - `utils/config.py`: Configuration management
   - `utils/embeddings.py`: Vector embedding utilities
   - `utils/validation.py`: Data validation utilities

### Phase 2: Frontend Implementation
1. **Create Streamlit application**
   - `frontend/streamlit_app.py`: Main application
   - `frontend/components/`: Reusable UI components

2. **Implement core UI components**
   - Script generation interface
   - Quality evaluation dashboard
   - Script comparison tools

### Phase 3: Integration & Testing
1. **Create comprehensive test suite**
   - Unit tests for all components
   - Integration tests for end-to-end flows
   - Performance tests for quality gates

2. **Implement validation gates**
   - Syntax and style checks
   - Quality threshold validation
   - Performance benchmarking

## Validation Gates

### Level 1: Syntax & Style
```bash
# Run these FIRST - fix any errors before proceeding
ruff check . --fix              # Auto-fix style issues
mypy .                          # Type checking

# Expected: No errors. If errors, READ and fix.
```

### Level 2: Unit Tests
```python
# test_script_generation.py
async def test_script_generation_pipeline():
    """Test complete script generation pipeline"""
    # Test script generation end-to-end
    pass

async def test_quality_evaluation():
    """Test quality evaluation system"""
    # Test quality scoring across all dimensions
    pass

async def test_multi_agent_orchestration():
    """Test multi-agent coordination"""
    # Test agent communication and task delegation
    pass

# test_frontend.py
def test_streamlit_interface():
    """Test Streamlit app functionality"""
    # Test UI components and user interactions
    pass
```

```bash
# Run tests iteratively until passing:
pytest tests/ -v --cov=. --cov-report=term-missing

# If failing: Debug specific test, fix code, re-run
```

### Level 3: Integration Test
```bash
# Test complete application
streamlit run frontend/streamlit_app.py

# Expected interaction:
# 1. Select customer segment (VVIP, Multi-timer, One-timer, Explorer)
# 2. Choose product category (Handbags, Accessories, Ready-to-wear, Home)
# 3. Set tone (Sophisticated, Professional, Friendly, Educational, Exclusive)
# 4. Set length (Short, Medium, Long)
# 5. Generate scripts - should create 5 options in <5 seconds
# 6. Quality evaluation - should score across 5 dimensions
# 7. Script comparison and selection
# 8. Feedback collection and storage
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check .`
- [ ] No type errors: `mypy .`
- [ ] Script generation completes in <5 seconds
- [ ] Quality evaluation scores all 5 dimensions
- [ ] Multi-agent orchestration works correctly
- [ ] Streamlit interface is responsive and intuitive
- [ ] Error cases handled gracefully
- [ ] Performance targets met
- [ ] README includes clear setup instructions
- [ ] Examples demonstrate all patterns correctly

---

## Anti-Patterns to Avoid
- ❌ Don't hardcode API endpoints - use configuration
- ❌ Don't skip quality evaluation - every script must be scored
- ❌ Don't ignore error handling - graceful degradation required
- ❌ Don't forget validation gates - test at each step
- ❌ Don't skip documentation - every component must be documented
- ❌ Don't ignore performance - meet <5 second target

## Confidence Score: 9/10

High confidence due to:
- Clear examples to follow from the codebase
- Well-documented external APIs and libraries
- Established patterns for AI orchestration
- Comprehensive validation gates
- Progressive implementation approach

Minor uncertainty on performance optimization, but clear targets and validation gates will ensure success.
