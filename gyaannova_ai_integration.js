/**
 * Gyaannova AI Integration Module
 * Add this to your existing learning.html to enable AI tutoring
 */

class GyaannovaAI {
    constructor(apiUrl = 'http://localhost:5000') {
        this.apiUrl = apiUrl;
        this.isConnected = false;
        this.checkConnection();
    }

    /**
     * Check if AI backend is running
     */
    async checkConnection() {
        try {
            const response = await fetch(`${this.apiUrl}/api/health`);
            const data = await response.json();
            this.isConnected = data.status === 'running';
            console.log('✅ Gyaannova AI connected:', data);
            return true;
        } catch (error) {
            this.isConnected = false;
            console.warn('⚠️ Gyaannova AI not connected. Start backend with: python gemma_tutor_backend.py');
            return false;
        }
    }

    /**
     * Ask the AI tutor a question
     * 
     * @param {string} question - The student's question
     * @param {number} grade - Class level (6-10)
     * @param {string} topic - Current topic (optional)
     * @param {boolean} hintOnly - Give hints instead of full answer
     * @returns {Promise<string>} AI's response
     */
    async ask(question, grade = 7, topic = null, hintOnly = false) {
        if (!this.isConnected) {
            await this.checkConnection();
        }

        if (!this.isConnected) {
            return "AI Tutor is not available. Please start the backend server.";
        }

        try {
            const response = await fetch(`${this.apiUrl}/api/ask`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    question: question,
                    grade: grade,
                    topic: topic,
                    learning_style: 'simple',
                    hint_only: hintOnly
                })
            });

            const data = await response.json();
            return data.answer;

        } catch (error) {
            console.error('Error asking AI:', error);
            return "Sorry, I couldn't process your question. Please try again.";
        }
    }

    /**
     * Generate practice questions on a topic
     * 
     * @param {string} topic - Topic to generate questions for
     * @param {number} grade - Class level (6-10)
     * @param {number} count - Number of questions to generate
     * @returns {Promise<string>} Generated questions
     */
    async generateQuestions(topic, grade = 7, count = 5) {
        if (!this.isConnected) {
            await this.checkConnection();
        }

        if (!this.isConnected) {
            return "AI Tutor is not available. Please start the backend server.";
        }

        try {
            const response = await fetch(`${this.apiUrl}/api/generate-questions`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    grade: grade,
                    count: count
                })
            });

            const data = await response.json();
            return data.questions;

        } catch (error) {
            console.error('Error generating questions:', error);
            return "Sorry, I couldn't generate questions. Please try again.";
        }
    }

    /**
     * Get explanation for a concept
     * 
     * @param {string} concept - Concept to explain
     * @param {number} grade - Class level
     * @param {string} topic - Subject topic
     * @returns {Promise<string>} Explanation
     */
    async explainConcept(concept, grade, topic) {
        return this.ask(`Explain ${concept} in simple terms`, grade, topic, false);
    }

    /**
     * Get hint for a problem
     * 
     * @param {string} problem - The problem statement
     * @param {number} grade - Class level
     * @param {string} topic - Subject topic
     * @returns {Promise<string>} Hint
     */
    async getHint(problem, grade, topic) {
        return this.ask(problem, grade, topic, true);
    }
}

// Initialize the AI
const gyaannovaAI = new GyaannovaAI();

// ============================================================================
// INTEGRATION EXAMPLES
// ============================================================================

/**
 * Example 1: Add "Ask AI" button to your quiz
 */
function addAskAIButton() {
    // Add this button to your quiz interface
    const aiButton = document.createElement('button');
    aiButton.textContent = '🤖 Ask AI Tutor';
    aiButton.className = 'ai-tutor-btn';
    aiButton.onclick = async () => {
        const question = getCurrentQuestion(); // Your function to get current question
        const grade = getCurrentGrade(); // Your function to get current grade
        const topic = getCurrentTopic(); // Your function to get current topic
        
        const explanation = await gyaannovaAI.explainConcept(question, grade, topic);
        displayAIResponse(explanation); // Your function to display the response
    };
    
    // Add button to your quiz container
    document.querySelector('.quiz-container').appendChild(aiButton);
}

/**
 * Example 2: Show explanation when student gets answer wrong
 */
async function handleWrongAnswer(question, grade, topic) {
    const explanation = await gyaannovaAI.ask(
        `Explain this concept: ${question}`,
        grade,
        topic,
        false
    );
    
    // Show explanation in a modal or alert
    showExplanationModal(explanation);
}

/**
 * Example 3: Generate practice questions for a topic
 */
async function generatePracticeQuiz(topic, grade) {
    const questions = await gyaannovaAI.generateQuestions(topic, grade, 5);
    
    // Parse and display the questions
    displayPracticeQuestions(questions);
}

/**
 * Example 4: Add "Get Hint" button for difficult questions
 */
async function showHint(question, grade, topic) {
    const hint = await gyaannovaAI.getHint(question, grade, topic);
    
    // Display hint without revealing full answer
    displayHint(hint);
}

/**
 * Example 5: AI-powered doubt solver
 */
async function solveDoubt() {
    const doubtInput = document.getElementById('doubt-input').value;
    const grade = document.getElementById('grade-select').value;
    const topic = document.getElementById('topic-select').value;
    
    const answer = await gyaannovaAI.ask(doubtInput, grade, topic);
    
    document.getElementById('ai-response').textContent = answer;
}

// ============================================================================
// HELPER FUNCTIONS (Implement these based on your app)
// ============================================================================

function getCurrentQuestion() {
    // Return the current question text
    return document.querySelector('.current-question')?.textContent || '';
}

function getCurrentGrade() {
    // Return the current grade/class
    return parseInt(localStorage.getItem('selectedGrade')) || 7;
}

function getCurrentTopic() {
    // Return the current topic
    return localStorage.getItem('selectedTopic') || '';
}

function displayAIResponse(response) {
    // Display AI response in your UI
    const modal = document.createElement('div');
    modal.className = 'ai-response-modal';
    modal.innerHTML = `
        <div class="modal-content">
            <h3>🤖 AI Tutor Says:</h3>
            <p>${response}</p>
            <button onclick="this.parentElement.parentElement.remove()">Close</button>
        </div>
    `;
    document.body.appendChild(modal);
}

function showExplanationModal(explanation) {
    displayAIResponse(explanation);
}

function displayPracticeQuestions(questions) {
    console.log('Practice Questions:', questions);
    // Implement your UI to display the questions
}

function displayHint(hint) {
    alert('💡 Hint: ' + hint);
}

// ============================================================================
// CSS STYLES (Add to your CSS file)
// ============================================================================

const aiStyles = `
<style>
.ai-tutor-btn {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    margin: 10px 0;
    transition: transform 0.2s, box-shadow 0.2s;
}

.ai-tutor-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
}

.ai-response-modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
}

.ai-response-modal .modal-content {
    background: white;
    padding: 30px;
    border-radius: 15px;
    max-width: 600px;
    max-height: 80vh;
    overflow-y: auto;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.ai-response-modal h3 {
    color: #667eea;
    margin-bottom: 15px;
}

.ai-response-modal p {
    line-height: 1.6;
    color: #333;
    white-space: pre-wrap;
}

.ai-response-modal button {
    background: #667eea;
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 8px;
    cursor: pointer;
    margin-top: 15px;
}
</style>
`;

// ============================================================================
// USAGE IN YOUR EXISTING CODE
// ============================================================================

/*
// In your learning.html, add this script tag:
<script src="gyaannova_ai_integration.js"></script>

// Then use it anywhere:

// 1. When quiz loads
addAskAIButton();

// 2. When student answers incorrectly
if (!isCorrect) {
    handleWrongAnswer(question, grade, topic);
}

// 3. In your doubt solver section
document.getElementById('ask-doubt-btn').onclick = solveDoubt;

// 4. Generate practice questions
document.getElementById('practice-btn').onclick = () => {
    generatePracticeQuiz(currentTopic, currentGrade);
};

*/

console.log('✅ Gyaannova AI Integration loaded');
console.log('📚 Use gyaannovaAI.ask() to interact with the AI');
console.log('🚀 Make sure backend is running: python gemma_tutor_backend.py');
