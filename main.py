import streamlit as st
import requests
import json
import time

# Page configuration
st.set_page_config(
    page_title=" AI Quiz Generator",
    page_icon=" ",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .quiz-question {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .answer-section {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .debug-section {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    .error-section {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'quiz_generated' not in st.session_state:
    st.session_state.quiz_generated = False
if 'quiz_content' not in st.session_state:
    st.session_state.quiz_content = ""
if 'show_answers' not in st.session_state:
    st.session_state.show_answers = False
if 'debug_logs' not in st.session_state:
    st.session_state.debug_logs = []

def log_debug(message):
    """Add debug message with timestamp"""
    timestamp = time.strftime("%H:%M:%S")
    st.session_state.debug_logs.append(f"[{timestamp}] {message}")
    if len(st.session_state.debug_logs) > 20:  # Keep only last 20 logs
        st.session_state.debug_logs.pop(0)

def test_ollama_connection():
    """Test Ollama connection and return status"""
    try:
        log_debug("Testing Ollama connection...")
        response = requests.get("http://localhost:11434/api/tags", timeout=10)
        
        if response.status_code == 200:
            models = response.json()
            available_models = [model['name'] for model in models.get('models', [])]
            log_debug(f"✅ Ollama connected. Models: {available_models}")
            return True, available_models
        else:
            log_debug(f"❌ Ollama responded with status {response.status_code}")
            return False, f"HTTP {response.status_code}"
            
    except requests.exceptions.ConnectionError:
        log_debug("❌ Connection refused - Ollama not running")
        return False, "Connection refused - Ollama not running on port 11434"
    except requests.exceptions.Timeout:
        log_debug("❌ Connection timeout")
        return False, "Connection timeout"
    except Exception as e:
        log_debug(f"❌ Unexpected error: {str(e)}")
        return False, f"Error: {str(e)}"

def call_ollama_directly(prompt, model="llama3.2:1b"):
    """Direct API call to Ollama"""
    try:
        log_debug(f"Making direct call to Ollama with model: {model}")
        
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 1000,
                "stop": ["Human:", "Assistant:"]
            }
        }
        
        log_debug("Sending request to Ollama...")
        response = requests.post(url, json=payload, timeout=120)  # 2 minute timeout
        
        if response.status_code == 200:
            result = response.json()
            log_debug("✅ Got response from Ollama")
            return result.get('response', 'No response content'), None
        else:
            error_msg = f"HTTP {response.status_code}: {response.text}"
            log_debug(f"❌ Ollama API error: {error_msg}")
            return None, error_msg
            
    except requests.exceptions.Timeout:
        error_msg = "Request timeout (120s) - model might be too slow"
        log_debug(f"❌ {error_msg}")
        return None, error_msg
    except Exception as e:
        error_msg = f"API call failed: {str(e)}"
        log_debug(f"❌ {error_msg}")
        return None, error_msg

def generate_quiz_direct(subject, num_questions, model="llama3.2:1b"):
    """Generate quiz using direct Ollama API calls"""
    try:
        log_debug(f"Starting quiz generation: {num_questions} {subject} questions")
        
        prompt = f"""Create {num_questions} multiple choice questions about {subject} for intermediate level students.

IMPORTANT FORMAT REQUIREMENTS:
1. Number each question clearly (Question 1:, Question 2:, etc.)
2. Provide exactly 4 options labeled A), B), C), D) for each question
3. After all questions, add a section called "ANSWERS:" 
4. For each answer, write: Question X: [Letter] - [Brief explanation]

Example format:
Question 1: What is the speed of light in vacuum?
A) 299,792,458 m/s
B) 300,000,000 m/s  
C) 186,000 miles/s
D) 3 x 10^8 km/s

Question 2: [Next question...]
A) [Option A]
B) [Option B]
C) [Option C]  
D) [Option D]

ANSWERS:
Question 1: A - The exact speed of light in vacuum is 299,792,458 m/s
Question 2: [Letter] - [Explanation]

Subject: {subject}
Number of questions: {num_questions}
Difficulty: Intermediate

Generate the quiz now:"""

        # Make the API call
        response, error = call_ollama_directly(prompt, model)
        
        if error:
            return f"❌ Error: {error}"
        
        if response:
            log_debug(f"✅ Quiz generated successfully ({len(response)} characters)")
            return response
        else:
            log_debug("❌ Empty response from model")
            return "❌ No content generated"
            
    except Exception as e:
        error_msg = f"Quiz generation failed: {str(e)}"
        log_debug(f"❌ {error_msg}")
        return error_msg

def main():
    # Header
    st.markdown('<h1 class="main-header">🧠 AI Quiz Generator</h1>', unsafe_allow_html=True)
    
    # Clear logs button
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("🗑️ Clear Logs"):
            st.session_state.debug_logs = []
            st.rerun()
    with col2:
        debug_mode = st.checkbox("🔧 Debug Mode", value=True)
    
    st.markdown("---")
    
    # Test connection first
    with st.spinner("🔌 Testing Ollama connection..."):
        is_connected, connection_info = test_ollama_connection()
    
    # Show connection status
    if is_connected:
        st.success(f"✅ Connected to Ollama! Available models: {', '.join(connection_info)}")
    else:
        st.error(f"❌ Cannot connect to Ollama: {connection_info}")
        st.markdown("""
        **Fix this by running these commands:**
        ```bash
        # Terminal 1: Start Ollama
        ollama serve
        
        # Terminal 2: Pull a model
        ollama pull llama3.2:1b
        # OR try: ollama pull llama2
        # OR try: ollama pull codellama
        ```
        Then refresh this page.
        """)
        
        # Show debug logs if connection failed
        if debug_mode and st.session_state.debug_logs:
            with st.expander("🔧 Debug Logs"):
                for log in st.session_state.debug_logs:
                    st.text(log)
        return
    
    # Sidebar for quiz settings
    with st.sidebar:
        st.header("🎯 Quiz Settings")
        
        # Model selection
        if is_connected and connection_info:
            selected_model = st.selectbox(
                "🤖 Model:",
                options=connection_info,
                help="Choose which AI model to use"
            )
        else:
            selected_model = "llama3.2:1b"
            st.info("Using default model (connection needed to see available models)")
        
        # Subject selection
        subject = st.selectbox(
            "📚 Subject:",
            ["Physics", "Chemistry", "History", "Mathematics", "Biology", "Computer Science"]
        )
        
        # Number of questions
        num_questions = st.slider(
            "📝 Number of Questions:",
            min_value=1,
            max_value=5,  # Start small for testing
            value=2,      # Very small default
            help="Start with 2 questions to test the system"
        )
        
        st.markdown("---")
        
        # Generate button
        if st.button("🚀 Generate Quiz", type="primary", use_container_width=True):
            if not is_connected:
                st.error("❌ Please fix Ollama connection first!")
                return
                
            st.session_state.quiz_generated = False
            st.session_state.show_answers = False
            st.session_state.debug_logs = []  # Clear old logs
            
            # Show progress
            progress_placeholder = st.empty()
            log_placeholder = st.empty()
            
            try:
                with progress_placeholder.container():
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("🤖 Preparing request...")
                    progress_bar.progress(20)
                    time.sleep(0.5)
                    
                    status_text.text("📡 Sending to AI model...")
                    progress_bar.progress(40)
                    
                    # Generate quiz
                    result = generate_quiz_direct(subject, num_questions, selected_model)
                    
                    progress_bar.progress(80)
                    status_text.text("✅ Processing response...")
                    
                    st.session_state.quiz_content = result
                    st.session_state.quiz_generated = True
                    st.session_state.current_subject = subject
                    st.session_state.current_num_questions = num_questions
                    
                    progress_bar.progress(100)
                    status_text.text("✅ Quiz ready!")
                    
                    time.sleep(1)
                    progress_placeholder.empty()
                    
            except Exception as e:
                st.error(f"❌ Generation failed: {str(e)}")
                log_debug(f"❌ Generation exception: {str(e)}")
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if st.session_state.quiz_generated:
            st.success(f"✅ Generated {st.session_state.current_num_questions} {st.session_state.current_subject} questions!")
            
            # Display quiz content
            content = st.session_state.quiz_content
            
            # Check if generation was successful
            if content.startswith("❌"):
                st.markdown('<div class="error-section">', unsafe_allow_html=True)
                st.markdown("**Generation Error:**")
                st.markdown(content)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                # Split into questions and answers
                if "ANSWERS:" in content:
                    questions_part, answers_part = content.split("ANSWERS:", 1)
                else:
                    questions_part = content
                    answers_part = "No answers section found"
                
                # Display questions
                st.markdown("### 📝 Quiz Questions")
                st.markdown('<div class="quiz-question">', unsafe_allow_html=True)
                st.markdown(questions_part.strip())
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Control buttons
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("🔍 Show/Hide Answers"):
                        st.session_state.show_answers = not st.session_state.show_answers
                
                with col_b:
                    if st.button("🔄 Generate New Quiz"):
                        st.session_state.quiz_generated = False
                        st.rerun()
                
                # Display answers if toggled
                if st.session_state.show_answers:
                    st.markdown("### ✅ Answer Key")
                    st.markdown('<div class="answer-section">', unsafe_allow_html=True)
                    st.markdown("**ANSWERS:**")
                    st.markdown(answers_part.strip())
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            # Welcome message
            st.markdown("### 👋 Welcome to the AI Quiz Generator!")
            
            if is_connected:
                st.markdown("""
                🎯 **Ready to generate quizzes!**
                
                **How to use:**
                1. Select a subject and number of questions in the sidebar
                2. Click "Generate Quiz" 
                3. Review questions and show answers when ready
                
                **Tips:**
                - Start with 2 questions to test the system
                - Enable Debug Mode to see what's happening
                - Try different models if one doesn't work well
                """)
            else:
                st.markdown("""
                ⚠️ **Ollama connection required**
                
                Please start Ollama and pull a model first:
                ```bash
                ollama serve
                ollama pull llama3.2:1b
                ```
                """)
    
    with col2:
        # Status panel
        st.markdown("### 📊 Status")
        
        if is_connected:
            st.success("🟢 Ollama: Connected")
        else:
            st.error("🔴 Ollama: Disconnected")
        
        if st.session_state.quiz_generated:
            st.info(f"📝 Last: {st.session_state.current_subject}")
            st.info(f"❓ Questions: {st.session_state.current_num_questions}")
        
        # Debug logs
        if debug_mode:
            st.markdown("### 🔧 Debug Logs")
            if st.session_state.debug_logs:
                log_container = st.container()
                with log_container:
                    # Show last 10 logs
                    for log in st.session_state.debug_logs[-10:]:
                        st.text(log)
            else:
                st.info("No debug logs yet")
        
        # Quick help
        st.markdown("### 💡 Quick Help")
        st.markdown("""
        **Common Issues:**
        - **No response**: Check Ollama is running
        - **Slow generation**: Try smaller model
        - **Error 404**: Model not installed
        - **Timeout**: Reduce question count
        
        **Test Ollama:**
        Visit http://localhost:11434 in browser
        """)

if __name__ == "__main__":
    main()