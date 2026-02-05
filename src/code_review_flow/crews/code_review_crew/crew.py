"""Code Review Crew definition."""

from crewai import Agent, Crew, Task
from crewai.project import CrewBase, agent, crew, task
from pydantic import BaseModel, Field
from typing import List

from code_review_flow.crews.code_review_crew.guardrails.guardrails import guardrails


# Define the output structure for summarize_findings task
class SummarizeFindingsOutput(BaseModel):
    """Output structure for the summarize findings task."""
    confidence: int = Field(description="Confidence score between 0 and 100")
    findings: str = Field(description="Summary of key findings from both analyses")
    fix: List[dict] = Field(description="List of issues that must be fixed with solutions and explanations")
    recommendations: str = Field(description="Additional recommendations or observations")


@CrewBase
class CodeReviewCrew():
    """Code Review Crew for analyzing code quality and security."""
    
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'
    
    @agent
    def code_quality_engineer(self) -> Agent:
        """Code Quality Engineer agent."""
        return Agent(
            config=self.agents_config['code_quality_engineer'],
            verbose=True,
            allow_delegation=False
        )
    
    @agent
    def security_engineer(self) -> Agent:
        """Security Engineer agent."""
        return Agent(
            config=self.agents_config['security_engineer'],
            verbose=True,
            allow_delegation=False
        )
    
    @agent
    def review_summarizer(self) -> Agent:
        """Review Summarizer agent."""
        return Agent(
            config=self.agents_config['review_summarizer'],
            verbose=True,
            allow_delegation=False
        )
    
    @task
    def analyze_code_quality(self) -> Task:
        """Task to analyze code quality."""
        return Task(
            config=self.tasks_config['analyze_code_quality'],
            agent=self.code_quality_engineer()
        )
    
    @task
    def review_security(self) -> Task:
        """Task to review security."""
        return Task(
            config=self.tasks_config['review_security'],
            agent=self.security_engineer()
        )
    
    @task
    def summarize_findings(self) -> Task:
        """Task to summarize findings from both reviews."""
        return Task(
            config=self.tasks_config['summarize_findings'],
            agent=self.review_summarizer(),
            context=[
                self.analyze_code_quality(),
                self.review_security()
            ],
            output_pydantic=SummarizeFindingsOutput
        )
    
    @crew
    def crew(self) -> Crew:
        """Creates the Code Review Crew."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            guardrails=guardrails,
            verbose=True
        )
