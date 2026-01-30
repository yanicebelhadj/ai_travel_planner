# src/latest_ai_development/crew.py
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
import os
from crewai import LLM
from latest_ai_development.tools.weather_tool import OpenWeatherMapTool
from latest_ai_development.tools.amadeus_tool import AmadeusFlightOffersTool

@CrewBase
class LatestAiDevelopmentCrew:
  """LatestAiDevelopment crew"""

  def __init__(self):
    self.llm = LLM(
      model=os.getenv("LLM_MODEL", "ollama/llama3.2:latest"),
      base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
      temperature=0.2,
    )

  @agent
  def researcher(self) -> Agent:
    return Agent(
      config=self.agents_config['researcher'],
      verbose=True,
      tools=[],
      llm=self.llm
    )

  @agent
  def reporting_analyst(self) -> Agent:
    return Agent(
      config=self.agents_config['reporting_analyst'],
      verbose=True,
      llm=self.llm
    )

  @task
  def research_task(self) -> Task:
    return Task(
      config=self.tasks_config['research_task'],
    )

  @task
  def reporting_task(self) -> Task:
    return Task(
      config=self.tasks_config['reporting_task'],
      output_file='output/report.md' # This is the file that will be contain the final report.
    )

  @crew
  def crew(self) -> Crew:
    """Creates the LatestAiDevelopment crew"""
    return Crew(
      agents=self.agents, # Automatically created by the @agent decorator
      tasks=self.tasks, # Automatically created by the @task decorator
      process=Process.sequential,
      verbose=True,
    )