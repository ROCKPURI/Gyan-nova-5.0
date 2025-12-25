/**
 * Live Question Integration for Gyaannova
 * Generates real questions using Gemma AI instead of placeholders
 * 
 * Add this to your learning.html to enable AI-generated questions
 */

class LiveQuestionLoader {
    constructor(apiUrl = 'http://localhost:8080') {
        this.apiUrl = apiUrl;
        this.currentQuiz = [];
        this.currentQuestionIndex = 0;
    }

    /**
     * Generate a complete quiz for a topic
     */
    async generateQuiz(topic, grade, numQuestions = 5, difficulty = 'mixed') {
        try {
            console.log(`🤖 Generating ${numQuestions} questions for ${topic}...`);

            // Show loading state
            this.showLoadingState(`Generating ${numQuestions} questions using AI...`);

            const response = await fetch(`${this.apiUrl}/api/generate-quiz`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    grade: grade,
                    num_questions: numQuestions,
                    difficulty: difficulty
                })
            });

            if (!response.ok) {
                throw new Error('Failed to generate quiz');
            }

            const data = await response.json();
            this.currentQuiz = data.questions;
            this.currentQuestionIndex = 0;

            console.log(`✅ Generated ${data.total} questions`);

            return this.currentQuiz;

        } catch (error) {
            console.error('Error generating quiz:', error);

            // Show error message
            this.showErrorState('AI question generator is not available. Using fallback questions.');

            // Return fallback questions
            return this.getFallbackQuestions(topic, grade, numQuestions);
        }
    }

    /**
     * Generate a single question
     */
    async generateSingleQuestion(topic, grade, difficulty = 'medium', questionNumber = 1) {
        try {
            const response = await fetch(`${this.apiUrl}/api/generate-question`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic: topic,
                    grade: grade,
                    difficulty: difficulty,
                    question_number: questionNumber
                })
            });

            if (!response.ok) {
                throw new Error('Failed to generate question');
            }

            const question = await response.json();
            return question;

        } catch (error) {
            console.error('Error generating question:', error);
            return this.getFallbackQuestion(topic, grade);
        }
    }

    /**
     * Get next question from current quiz
     */
    getNextQuestion() {
        if (this.currentQuestionIndex < this.currentQuiz.length) {
            const question = this.currentQuiz[this.currentQuestionIndex];
            this.currentQuestionIndex++;
            return question;
        }
        return null;
    }

    /**
     * Check if quiz is complete
     */
    isQuizComplete() {
        return this.currentQuestionIndex >= this.currentQuiz.length;
    }

    /**
     * Get current progress
     */
    getProgress() {
        return {
            current: this.currentQuestionIndex,
            total: this.currentQuiz.length,
            percentage: (this.currentQuestionIndex / this.currentQuiz.length) * 100
        };
    }

    /**
     * Display question in UI
     */
    displayQuestion(question, containerSelector = '#question-container') {
        const container = document.querySelector(containerSelector);
        if (!container) return;

        const html = `
            <div class="question-card">
                <div class="question-header">
                    <span class="question-number">Question ${this.currentQuestionIndex}</span>
                    <span class="difficulty-badge ${question.difficulty}">${question.difficulty}</span>
                </div>
                
                <div class="question-text">
                    ${question.question}
                </div>
                
                <div class="options-container">
                    ${question.options.map((option, index) => `
                        <div class="option" data-option="${option.charAt(0)}">
                            <input type="radio" 
                                   name="answer" 
                                   id="option-${index}" 
                                   value="${option.charAt(0)}">
                            <label for="option-${index}">${option}</label>
                        </div>
                    `).join('')}
                </div>
                
                <div class="question-actions">
                    <button class="btn-submit" onclick="liveQuestions.checkAnswer('${question.correct_answer}', '${question.explanation}')">
                        Submit Answer
                    </button>
                </div>
            </div>
        `;

        container.innerHTML = html;
    }

    /**
     * Check answer and show feedback
     */
    checkAnswer(correctAnswer, explanation) {
        const selected = document.querySelector('input[name="answer"]:checked');

        if (!selected) {
            alert('Please select an answer!');
            return;
        }

        const userAnswer = selected.value;
        const isCorrect = userAnswer === correctAnswer;

        // Show feedback
        this.showFeedback(isCorrect, correctAnswer, explanation);

        // Update score
        if (isCorrect) {
            this.updateScore(1);
        }

        // Show next button
        setTimeout(() => {
            this.showNextButton();
        }, 2000);
    }

    /**
     * Show feedback
     */
    showFeedback(isCorrect, correctAnswer, explanation) {
        const feedbackHtml = `
            <div class="feedback ${isCorrect ? 'correct' : 'incorrect'}">
                <div class="feedback-icon">
                    ${isCorrect ? '✅' : '❌'}
                </div>
                <div class="feedback-text">
                    <strong>${isCorrect ? 'Correct!' : 'Incorrect'}</strong>
                    ${!isCorrect ? `<p>The correct answer is: ${correctAnswer}</p>` : ''}
                    <p class="explanation">${explanation}</p>
                </div>
            </div>
        `;

        const container = document.querySelector('.question-card');
        if (container) {
            container.insertAdjacentHTML('beforeend', feedbackHtml);
        }

        // Disable options
        document.querySelectorAll('input[name="answer"]').forEach(input => {
            input.disabled = true;
        });
    }

    /**
     * Show next button
     */
    showNextButton() {
        const actionsDiv = document.querySelector('.question-actions');
        if (actionsDiv) {
            actionsDiv.innerHTML = `
                <button class="btn-next" onclick="liveQuestions.loadNextQuestion()">
                    ${this.isQuizComplete() ? 'Finish Quiz' : 'Next Question →'}
                </button>
            `;
        }
    }

    /**
     * Load next question
     */
    async loadNextQuestion() {
        if (this.isQuizComplete()) {
            this.showQuizComplete();
            return;
        }

        const nextQuestion = this.getNextQuestion();
        if (nextQuestion) {
            this.displayQuestion(nextQuestion);
        }
    }

    /**
     * Show loading state
     */
    showLoadingState(message) {
        const container = document.querySelector('#question-container');
        if (container) {
            container.innerHTML = `
                <div class="loading-state">
                    <div class="spinner"></div>
                    <p>${message}</p>
                </div>
            `;
        }
    }

    /**
     * Show error state
     */
    showErrorState(message) {
        console.warn(message);
        // Could show a toast notification here
    }

    /**
     * Show quiz complete
     */
    showQuizComplete() {
        const container = document.querySelector('#question-container');
        if (container) {
            const progress = this.getProgress();
            container.innerHTML = `
                <div class="quiz-complete">
                    <h2>🎉 Quiz Complete!</h2>
                    <p>You answered ${progress.total} questions</p>
                    <button class="btn-primary" onclick="location.reload()">
                        Take Another Quiz
                    </button>
                </div>
            `;
        }
    }

    /**
     * Update score (implement based on your UI)
     */
    updateScore(points) {
        // Implement based on your existing score system
        console.log(`Score +${points}`);
    }

    /**
     * Fallback questions if AI is unavailable
     */
    getFallbackQuestions(topic, grade, num) {
        const fallback = [];
        for (let i = 0; i < num; i++) {
            fallback.push(this.getFallbackQuestion(topic, grade, i + 1));
        }
        return fallback;
    }

    getFallbackQuestion(topic, grade, number = 1) {
        return {
            question: `Sample question ${number} about ${topic}`,
            options: [
                'A) Option A',
                'B) Option B',
                'C) Option C',
                'D) Option D'
            ],
            correct_answer: 'A',
            explanation: 'This is a fallback question. AI generator is not available.',
            topic: topic,
            grade: grade,
            difficulty: 'medium',
            type: 'MCQ'
        };
    }
}

// Initialize
const liveQuestions = new LiveQuestionLoader();

// ============================================================================
// USAGE EXAMPLES
// ============================================================================

/**
 * Example 1: Start a quiz when user selects topic
 */
async function startQuiz(topic, grade) {
    // Generate quiz
    const questions = await liveQuestions.generateQuiz(topic, grade, 5, 'mixed');

    // Display first question
    const firstQuestion = liveQuestions.getNextQuestion();
    if (firstQuestion) {
        liveQuestions.displayQuestion(firstQuestion);
    }
}

/**
 * Example 2: Generate single question on demand
 */
async function getNewQuestion(topic, grade) {
    const question = await liveQuestions.generateSingleQuestion(topic, grade, 'medium', 1);
    liveQuestions.displayQuestion(question);
}

/**
 * Example 3: Integration with existing quiz system
 */
async function loadAIQuiz() {
    const topic = document.getElementById('topic-select').value;
    const grade = document.getElementById('grade-select').value;

    // Show loading
    liveQuestions.showLoadingState('Generating your personalized quiz...');

    // Generate questions
    await liveQuestions.generateQuiz(topic, grade, 5);

    // Start quiz
    liveQuestions.loadNextQuestion();
}

// ============================================================================
// CSS STYLES (Add to your CSS file)
// ============================================================================

const styles = `
<style>
.question-card {
    background: white;
    padding: 30px;
    border-radius: 15px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.1);
    margin: 20px 0;
}

.question-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: 20px;
}

.difficulty-badge {
    padding: 5px 15px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
}

.difficulty-badge.easy {
    background: #d4edda;
    color: #155724;
}

.difficulty-badge.medium {
    background: #fff3cd;
    color: #856404;
}

.difficulty-badge.hard {
    background: #f8d7da;
    color: #721c24;
}

.question-text {
    font-size: 18px;
    font-weight: 500;
    margin-bottom: 25px;
    line-height: 1.6;
}

.options-container {
    margin: 20px 0;
}

.option {
    background: #f8f9fa;
    padding: 15px;
    margin: 10px 0;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    border: 2px solid transparent;
}

.option:hover {
    background: #e9ecef;
    border-color: #667eea;
}

.option input[type="radio"] {
    margin-right: 10px;
}

.option label {
    cursor: pointer;
    width: 100%;
}

.feedback {
    margin-top: 20px;
    padding: 20px;
    border-radius: 10px;
    animation: slideIn 0.3s ease-out;
}

.feedback.correct {
    background: #d4edda;
    border-left: 4px solid #28a745;
}

.feedback.incorrect {
    background: #f8d7da;
    border-left: 4px solid #dc3545;
}

.feedback-icon {
    font-size: 32px;
    margin-bottom: 10px;
}

.explanation {
    margin-top: 10px;
    font-style: italic;
    color: #666;
}

.loading-state {
    text-align: center;
    padding: 50px;
}

.spinner {
    border: 4px solid #f3f3f3;
    border-top: 4px solid #667eea;
    border-radius: 50%;
    width: 50px;
    height: 50px;
    animation: spin 1s linear infinite;
    margin: 0 auto 20px;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateY(-10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.btn-submit, .btn-next {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 12px 30px;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s;
}

.btn-submit:hover, .btn-next:hover {
    transform: translateY(-2px);
}

.quiz-complete {
    text-align: center;
    padding: 50px;
}

.quiz-complete h2 {
    color: #667eea;
    margin-bottom: 20px;
}
</style>
`;

console.log('✅ Live Question Generator loaded');
console.log('📝 Use: liveQuestions.generateQuiz(topic, grade, numQuestions)');
console.log('🚀 Make sure live_question_generator.py is running on port 5001');
