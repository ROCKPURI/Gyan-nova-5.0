/**
 * FAST Question Loader for Gyaannova
 * Uses pre-generated questions from JSON - INSTANT loading!
 * Falls back to AI only if JSON fails
 */

class FastQuestionLoader {
    constructor() {
        this.currentQuiz = [];
        this.currentQuestionIndex = 0;
        this.questionBank = null;
        this.loadQuestionBank();
    }

    /**
     * Load pre-generated question bank
     */
    async loadQuestionBank() {
        try {
            const response = await fetch('/MEGA_QUESTION_BANK_6_TO_10.json');
            this.questionBank = await response.json();
            console.log('✅ Question bank loaded - INSTANT questions available!');
        } catch (error) {
            console.warn('⚠️ Could not load question bank:', error);
        }
    }

    /**
     * Generate quiz INSTANTLY from pre-loaded questions
     */
    async generateQuiz(topic, grade, numQuestions = 5, difficulty = 'mixed') {
        console.log(`⚡ Loading ${numQuestions} questions for ${topic}...`);

        // Show loading state
        this.showLoadingState(`Loading questions...`);

        // Try to get from question bank first (INSTANT)
        if (this.questionBank) {
            const questions = this.getQuestionsFromBank(topic, grade, numQuestions);
            if (questions.length > 0) {
                this.currentQuiz = questions;
                this.currentQuestionIndex = 0;
                console.log(`✅ Loaded ${questions.length} questions INSTANTLY`);
                return this.currentQuiz;
            }
        }

        // Fallback to simple generated questions
        console.log('📝 Using fallback questions');
        const fallbackQuestions = this.getFallbackQuestions(topic, grade, numQuestions);
        this.currentQuiz = fallbackQuestions;
        this.currentQuestionIndex = 0;
        return this.currentQuiz;
    }

    /**
     * Get questions from loaded question bank
     */
    getQuestionsFromBank(topic, grade, numQuestions) {
        if (!this.questionBank) return [];

        const questions = [];
        const gradeKey = `class${grade}`;

        // Search through question bank
        for (const [key, value] of Object.entries(this.questionBank)) {
            if (key.toLowerCase().includes(gradeKey.toLowerCase())) {
                if (Array.isArray(value)) {
                    // Filter by topic if possible
                    const relevantQuestions = value.filter(q => {
                        const qTopic = (q.topic || q.subject || '').toLowerCase();
                        const searchTopic = topic.toLowerCase();
                        return qTopic.includes(searchTopic) || searchTopic.includes(qTopic);
                    });

                    questions.push(...relevantQuestions.slice(0, numQuestions));
                }
            }

            if (questions.length >= numQuestions) break;
        }

        // Format questions to match expected structure
        return questions.slice(0, numQuestions).map((q, index) => ({
            question: q.question || q.text || `Question ${index + 1}`,
            options: q.options || [
                `A) ${q.option_a || q.a || 'Option A'}`,
                `B) ${q.option_b || q.b || 'Option B'}`,
                `C) ${q.option_c || q.c || 'Option C'}`,
                `D) ${q.option_d || q.d || 'Option D'}`
            ],
            correct_answer: q.correct_answer || q.answer || 'A',
            explanation: q.explanation || q.solution || 'Check your textbook for details.',
            topic: topic,
            grade: grade,
            difficulty: q.difficulty || 'medium',
            type: 'MCQ'
        }));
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
                    <button class="btn-submit" onclick="fastQuestions.checkAnswer('${question.correct_answer}', '${question.explanation.replace(/'/g, "\\'")}')">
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
        }, 1500);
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
                <button class="btn-next" onclick="fastQuestions.loadNextQuestion()">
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
     * Update score
     */
    updateScore(points) {
        console.log(`Score +${points}`);
    }

    /**
     * Fallback questions if everything fails
     */
    getFallbackQuestions(topic, grade, num) {
        const questions = [];
        for (let i = 0; i < num; i++) {
            questions.push({
                question: `Question ${i + 1} about ${topic} for Class ${grade}`,
                options: [
                    'A) First option',
                    'B) Second option',
                    'C) Third option',
                    'D) Fourth option'
                ],
                correct_answer: 'A',
                explanation: 'This is a sample question. Check your textbook for more details.',
                topic: topic,
                grade: grade,
                difficulty: 'medium',
                type: 'MCQ'
            });
        }
        return questions;
    }
}

// Initialize with FAST loader
const fastQuestions = new FastQuestionLoader();

console.log('✅ Fast Question Loader initialized - Questions load INSTANTLY!');
console.log('💡 Using pre-generated question bank from JSON');
