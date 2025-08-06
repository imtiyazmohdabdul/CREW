import os
from crewai import Agent, Task, Crew, LLM

# ✅ Set environment variables for Ollama
os.environ["OPENAI_API_KEY"] = "ollama"

# ✅ Use CrewAI's LLM class with a small model
llm = LLM(
    model="ollama/llama3.2:1b",
    base_url="http://localhost:11434"
)

# 🎯 Quiz Generator Agent
quiz_generator = Agent(
    role="Quiz Content Creator",
    goal="Create engaging intermediate-level quiz questions with multiple choice answers",
    backstory="You are an experienced educator who specializes in creating challenging but fair quiz questions for intermediate students. You always provide exactly 4 options (A, B, C, D) and clearly indicate the correct answer.",
    llm=llm,
    verbose=True
)

# 🎯 Answer Validator Agent  
answer_validator = Agent(
    role="Quiz Answer Validator",
    goal="Verify quiz answers are correct and provide detailed explanations",
    backstory="You are a subject matter expert who double-checks quiz answers for accuracy and provides clear explanations for why each answer is correct.",
    llm=llm,
    verbose=True
)

def create_quiz(subject, num_questions=5):
    """
    Generate a quiz for a specific subject
    
    Args:
        subject (str): The subject for the quiz (Physics, Chemistry, or History)
        num_questions (int): Number of questions to generate (default: 5)
    
    Returns:
        str: Generated quiz with answers
    """
    
    # Task 1: Generate Quiz Questions
    quiz_task = Task(
        description=f"""
        Create {num_questions} intermediate-level multiple choice questions about {subject}.
        
        Requirements:
        - Questions should be challenging but appropriate for intermediate students
        - Each question must have exactly 4 options labeled A, B, C, D
        - Cover different subtopics within {subject}
        - Include a mix of conceptual and application-based questions
        
        Format each question as:
        Question X: [Question text]
        A) [Option A]
        B) [Option B] 
        C) [Option C]
        D) [Option D]
        
        Subject: {subject}
        Difficulty: Intermediate
        """,
        expected_output=f"A well-formatted quiz with {num_questions} multiple choice questions about {subject}, each with 4 options (A-D).",
        agent=quiz_generator
    )
    
    # Task 2: Provide Answers and Explanations
    answer_task = Task(
        description=f"""
        For the quiz questions generated about {subject}, provide:
        1. The correct answer (A, B, C, or D) for each question
        2. A brief explanation of why that answer is correct
        3. Brief explanations of why the other options are incorrect
        
        Format as:
        ANSWERS:
        Question X: [Correct Letter] - [Brief explanation]
        Why other options are wrong:
        - [Letter]: [Brief reason]
        - [Letter]: [Brief reason]  
        - [Letter]: [Brief reason]
        """,
        expected_output=f"Complete answer key with explanations for all {num_questions} questions.",
        agent=answer_validator,
        context=[quiz_task]  # This task depends on the quiz_task output
    )
    
    # Create and run the crew
    quiz_crew = Crew(
        agents=[quiz_generator, answer_validator],
        tasks=[quiz_task, answer_task],
        verbose=True
    )
    
    try:
        result = quiz_crew.kickoff()
        return result
    except Exception as e:
        return f"Error generating quiz: {e}"

def main():
    """Main function to run the quiz generator"""
    
    print("🧠 QUIZ GENERATOR 🧠")
    print("=" * 50)
    print("Available subjects:")
    print("1. Physics")
    print("2. Chemistry") 
    print("3. History")
    print("=" * 50)
    
    # Subject selection
    subjects = {
        "1": "Physics",
        "2": "Chemistry", 
        "3": "History"
    }
    
    while True:
        choice = input("\nSelect a subject (1-3) or 'q' to quit: ").strip()
        
        if choice.lower() == 'q':
            print("Thanks for using the Quiz Generator!")
            break
            
        if choice not in subjects:
            print("Invalid choice. Please select 1, 2, 3, or 'q' to quit.")
            continue
            
        subject = subjects[choice]
        
        # Number of questions
        while True:
            try:
                num_questions = input(f"\nHow many questions for {subject}? (3-10, default 5): ").strip()
                if not num_questions:
                    num_questions = 5
                else:
                    num_questions = int(num_questions)
                    
                if 3 <= num_questions <= 10:
                    break
                else:
                    print("Please enter a number between 3 and 10.")
            except ValueError:
                print("Please enter a valid number.")
        
        print(f"\n🎯 Generating {num_questions} {subject} quiz questions...")
        print("This may take a moment...\n")
        
        # Generate the quiz
        quiz_result = create_quiz(subject, num_questions)
        
        print("\n" + "=" * 80)
        print(f"📝 {subject.upper()} QUIZ - INTERMEDIATE LEVEL")
        print("=" * 80)
        print(quiz_result)
        print("=" * 80)
        
        # Ask if user wants another quiz
        another = input("\nWould you like to generate another quiz? (y/n): ").strip().lower()
        if another != 'y':
            print("Thanks for using the Quiz Generator!")
            break

if __name__ == "__main__":
    main()