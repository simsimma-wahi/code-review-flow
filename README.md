# Code Review Flow - CrewAI Project

An intelligent code review system that automatically analyzes pull requests and provides comprehensive code quality and security reviews using CrewAI agents.

## Features

- **Intelligent Routing**: Automatically determines if changes require a full review or can be handled with a simple review
- **Parallel Processing**: Code quality and security reviews run in parallel for efficiency
- **Comprehensive Analysis**: Deep analysis of code quality, security vulnerabilities, and best practices
- **Flow-based Architecture**: Built with CrewAI Flows for flexible, maintainable workflows
- **Extensible Tools**: Agents can be enhanced with CrewAI tools for file reading, code search, web search, and custom integrations

## Flow Diagram

The Code Review Flow follows this structure:

![Flow Diagram](images/flow-diagram.png)

*Note: Add your flow diagram image to `images/flow-diagram.png`*

```
                    ┌───────────────┐
                    │ Read PR File  │
                    └───────┬───────┘
                            ▼
                    ┌───────────────┐
                    │Analyze Changes│
                    │   (Router)    │
                    └───────┬───────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
            ▼               ▼               ▼
      ┌─────────┐   ┌─────────────┐   ┌─────────┐
      │ SIMPLE  │   │   COMPLEX   │   │  ERROR  │
      └────┬────┘   └──────┬──────┘   └────┬────┘
           │               │               │
           ▼               ▼               │
    ┌──────────┐    ┌──────────────┐      │
    │  Simple  │    │ Full Crew    │      │
    │  Review  │    │   Review     │      │
    │  (LLM)   │    │  (Agents)    │      │
    └────┬─────┘    └──────┬───────┘      │
         │                  │              │
         └──────────┬───────┘              │
                    │                      │
                    ▼                      │
            ┌───────────────┐              │
            │ Make Final    │              │
            │   Decision    │              │
            └───────┬───────┘              │
                    │                      │
                    └──────────┬───────────┘
                               ▼
                        ┌──────────────┐
                        │ Print Result │
                        └──────────────┘
```

### Crew Structure

When a complex review is needed, the crew executes in parallel:

![Crew Structure](images/crew-structure.png)

*Note: Add your crew structure diagram to `images/crew-structure.png`*

```
┌─────────────────────────────────────────────────────────┐
│              Code Review Crew                           │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────┐      ┌──────────────────┐         │
│  │ Code Quality    │      │   Security       │         │
│  │   Engineer      │      │   Engineer       │         │
│  └────────┬────────┘      └────────┬─────────┘         │
│           │                       │                    │
│           ▼                       ▼                    │
│  ┌──────────────────┐      ┌──────────────────┐         │
│  │ Analyze Code     │      │  Review Security │         │
│  │    Quality       │      │                  │         │
│  └────────┬────────┘      └────────┬─────────┘         │
│           │                       │                    │
│           └───────────┬───────────┘                    │
│                       ▼                                 │
│              ┌──────────────────┐                       │
│              │ Review Summarizer│                       │
│              └────────┬─────────┘                       │
│                       ▼                                 │
│              ┌──────────────────┐                       │
│              │ Summarize        │                       │
│              │   Findings       │                       │
│              └──────────────────┘                       │
└─────────────────────────────────────────────────────────┘
```

## Project Structure

```
code_review_flow/
├── src/
│   └── code_review_flow/
│       ├── main.py                          # Flow definition
│       └── crews/
│           └── code_review_crew/
│               ├── crew.py                   # Crew definition
│               ├── config/
│               │   ├── agents.yaml          # Agent configurations
│               │   └── tasks.yaml          # Task configurations
│               └── guardrails/
│                   └── guardrails.py       # Guardrails for safety
├── pr_file.diff                            # Sample PR file for testing
├── requirements.txt                        # Python dependencies
└── README.md                               # This file
```

## Prerequisites

- Python 3.11+
- CrewAI 1.3.0+
- OpenAI API key (or other LLM provider)

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd code_review_flow
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   # Or
   pip install crewai[tools]==1.3.0
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

4. **Configure your API key**
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   # Or add to .env file
   ```

## Usage

### Verify Setup

Before running, verify your setup:
```bash
python test_setup.py
```

This will verify:
- API key is configured
- Dependencies are installed
- Project imports work correctly

### Running the Flow

1. **Plot the flow** (visualize the workflow)
   ```bash
   crewai flow plot
   ```
   This creates `crewai_flow.html` with a visual representation of your flow.

2. **Run the flow**
   ```bash
   crewai run
   ```

   Or use the Python function:
   ```python
   from code_review_flow.main import kickoff
   result = kickoff()
   ```

### Using a Custom PR File

Edit `src/code_review_flow/main.py` and update the `pr_file_path` in `ReviewState`:

```python
class ReviewState(State):
    pr_file_path: str = "path/to/your/pr_file.diff"  # Update this
    ...
```

Or set it programmatically when kicking off the flow.

## Configuration

### Agents

Agents are defined in `config/agents.yaml`. The default agents include:
- **Code Quality Engineer**: Analyzes code quality, best practices, and maintainability
- **Security Engineer**: Reviews security vulnerabilities and potential risks
- **Review Summarizer**: Consolidates findings from both analyses

#### Agent Tools

Currently, agents use their LLM capabilities for code analysis. You can enhance agents with CrewAI tools by:

1. **Adding tools to agents** in `crew.py`:
   ```python
   from crewai_tools import FileReadTool, CodeDocsSearchTool
   
   @agent
   def code_quality_engineer(self) -> Agent:
       return Agent(
           config=self.agents_config['code_quality_engineer'],
           tools=[FileReadTool(), CodeDocsSearchTool()],
           verbose=True
       )
   ```

2. **Available CrewAI Tools** (included with `crewai[tools]`):
   - `FileReadTool` - Read and analyze code files
   - `CodeDocsSearchTool` - Search code documentation
   - `DirectoryReadTool` - Read directory structures
   - `GitHubSearchTool` - Search GitHub repositories
   - `WebsiteSearchTool` - Search the web for best practices
   - `SerperDevTool` - Advanced web search
   - And many more from the CrewAI tools ecosystem

3. **Custom Tools**: You can create custom tools for specific needs like:
   - Static code analysis integration
   - Security scanning tools
   - Code quality metrics
   - Dependency vulnerability checks

### Tasks

Tasks are defined in `config/tasks.yaml`. The flow includes:
- **Analyze Code Quality**: Parallel task for code quality analysis
- **Review Security**: Parallel task for security review
- **Summarize Findings**: Consolidates findings from both analyses

### Flow Structure

The flow follows this pattern:
1. **Read PR File**: Loads the pull request diff
2. **Analyze Changes**: Routes to SIMPLE or COMPLEX review based on change complexity
3. **Review Path**:
   - **Simple Review**: Quick LLM-based review for minor changes (typos, formatting, small fixes)
   - **Full Crew Review**: Comprehensive agent-based analysis with parallel code quality and security reviews
4. **Make Final Decision**: Synthesizes review results into actionable recommendations
5. **Return Result**: Provides final recommendation (Approve, Needs Changes, or Reject)

See the flow diagram above for a visual representation of the complete workflow.

## Customization

### Adding New Agents

1. Add agent definition to `config/agents.yaml`
2. Reference the agent in `config/tasks.yaml`
3. Update `crew.py` to include the new agent
4. Optionally add tools to enhance agent capabilities (see Agent Tools section above)

### Modifying Review Logic

1. Edit `main.py` to change flow routing logic
2. Update prompts in `tasks.yaml` for different review criteria
3. Adjust guardrails in `guardrails/guardrails.py`

### Changing LLM Provider

Update the LLM configuration in `main.py`:

```python
llm = LLM(
    model="your-model",
    provider="your-provider",  # e.g., "openai", "anthropic"
    temperature=0.7
)
```

## Troubleshooting

### Error: Module not found

**Problem**: Missing dependencies.

**Solution**:
```bash
pip install -r requirements.txt
```

### Error: API key not found

**Problem**: Environment variable not set.

**Solution**:
```bash
export OPENAI_API_KEY="your-key"
# Or create .env file with OPENAI_API_KEY=your-key
```

### Error: File not found

**Problem**: PR file path is incorrect.

**Solution**:
- Ensure the PR file exists in the project root
- Update `pr_file_path` in `src/code_review_flow/main.py` if using a different file

## Environment Variables

Required environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key (or equivalent for your LLM provider)

Optional:
- `CREWAI_TRACING`: Enable tracing (set to "true" for CrewAI Plus)
- `CREWAI_TRACE_ID`: Specific trace ID for debugging

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

[Add your license here]

## Support

For issues and questions:
- Check the troubleshooting section above
- Review CrewAI documentation: https://docs.crewai.com
- See `QUICKSTART.md` for quick setup guide

## Acknowledgments

Built with [CrewAI](https://github.com/joaomdmoura/crewAI) - Framework for orchestrating role-playing, autonomous AI agents.
