# Quick Start Guide

Get up and running with the Code Review Flow in minutes.

## Prerequisites

- Python 3.11 or higher
- OpenAI API key

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```
   
   Or export directly:
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

3. **Test the setup**
   ```bash
   # Verify your setup
   python test_setup.py
   
   # Visualize the flow
   crewai flow plot
   
   # Run the flow
   crewai run
   ```

## Using Your Own PR File

1. Create a diff file (e.g., `my_pr.diff`) in the project root
2. Update `src/code_review_flow/main.py` line 25:
   ```python
   pr_file_path: str = "my_pr.diff"
   ```
3. Run: `crewai run`

## Customization

- **Agents**: Edit `src/code_review_flow/crews/code_review_crew/config/agents.yaml`
- **Tasks**: Edit `src/code_review_flow/crews/code_review_crew/config/tasks.yaml`
- **Flow Logic**: Edit `src/code_review_flow/main.py`

## Troubleshooting

- **Module not found**: `pip install crewai[tools]==1.3.0`
- **API key not found**: Ensure `.env` file exists or export `OPENAI_API_KEY`
- **File not found**: Check that `pr_file.diff` exists or update `pr_file_path` in `main.py`

For more details, see `README.md`.
