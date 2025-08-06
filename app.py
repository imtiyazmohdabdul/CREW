import os
from crewai import Agent, Task, Crew, LLM

# ✅ Set environment variables for Ollama
os.environ["OPENAI_API_KEY"] = "ollama"  # Required by CrewAI but not used

# ✅ Use CrewAI's LLM class with a smaller model that fits your RAM
llm = LLM(
    model="ollama/llama3.2:1b",  # Much smaller model (1.3GB)
    base_url="http://localhost:11434"
)

# 🎯 Agent
info_agent = Agent(
    role="Information Agent",
    goal="Provide accurate and engaging educational content.",
    backstory="You're a brilliant researcher and communicator, known for simplifying complex topics.",
    llm=llm,
    verbose=True
)

# ✅ Task
task = Task(
    description="Tell me all about AI(Artificial Intelligence).",
    expected_output="Give a short summary and 7 bullet points about box jellyfish characteristics, habitat, and dangers.",
    agent=info_agent
)

# ✅ Crew
crew = Crew(
    agents=[info_agent],
    tasks=[task],
    verbose=True
)

# ✅ Run the crew
if __name__ == "__main__":
    try:
        result = crew.kickoff()
        print("\n" + "="*50)
        print("FINAL OUTPUT")
        print("="*50)
        print(result)
    except Exception as e:
        print(f"Error occurred: {e}")
        print("\nMake sure:")
        print("1. Ollama is running (ollama serve)")
        print("2. Pull a smaller model: ollama pull llama3.2:1b")
        print("3. Or try other small models:")
        print("   - ollama pull tinyllama (637MB)")
        print("   - ollama pull phi3:mini (2.3GB)")
        print("4. Check available models: ollama list")