/**
 * Gyaannova AI Quiz Engine
 * Powered by Gemma 2B via Ollama
 */

// Global variables
let selectedClass = null;
let selectedSubject = null;
let selectedTopic = null;
let currentQuestionIndex = 0;
let questions = [];
let score = 0;
let studentData = {};

document.addEventListener('DOMContentLoaded', function () {
    loadStudentData();
    populateClasses();
});

function loadStudentData() {
    const studentDataStr = localStorage.getItem('currentStudent');
    if (studentDataStr) {
        studentData = JSON.parse(studentDataStr);
        document.getElementById('studentName').textContent = studentData.name || 'Student';
        document.getElementById('studentClass').textContent = studentData.class ? `Class ${studentData.class}` : '';
    }
}

// Select class - jumps directly to topics
function selectClass(classNum, cardElement) {
    selectedClass = classNum;
    selectedSubject = null;
    selectedTopic = null;

    document.querySelectorAll('#classSelection .option-card').forEach(card => card.classList.remove('selected'));
    cardElement.classList.add('selected');

    document.getElementById('topicSection').style.display = 'block';
    document.getElementById('startButtonSection').style.display = 'none';

    populateCombinedTopics(classNum);
    anime({ targets: '#topicSection', translateY: [20, 0], opacity: [0, 1], duration: 500, easing: 'easeOutCubic' });
}

function populateCombinedTopics(classNum) {
    const topicSelection = document.getElementById('topicSelection');
    topicSelection.innerHTML = '';

    // Use the global CONTENT_DATABASE we created
    const mathTopics = window.CONTENT_DATABASE.mathematics[`class_${classNum}`]?.topics || [];
    const scienceTopics = window.CONTENT_DATABASE.science[`class_${classNum}`]?.topics || [];

    addTopicGroup('Mathematics', mathTopics, '📐', 'from-blue-500 to-blue-700');
    addTopicGroup('Science', scienceTopics, '🔬', 'from-green-500 to-green-700');
}

function addTopicGroup(subject, topics, icon, color) {
    if (topics.length === 0) return;

    const topicSelection = document.getElementById('topicSelection');

    const header = document.createElement('div');
    header.className = 'flex items-center mt-8 mb-4 border-b-2 border-gray-100 pb-2';
    header.innerHTML = `<div class="w-10 h-10 bg-gradient-to-br ${color} rounded-lg flex items-center justify-center text-xl mr-3">${icon}</div><h4 class="text-xl font-bold">${subject}</h4>`;
    topicSelection.appendChild(header);

    const grid = document.createElement('div');
    grid.className = 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4';

    topics.forEach(topic => {
        const card = document.createElement('div');
        card.className = 'option-card bg-white p-4 border-2 border-gray-100 rounded-xl cursor-pointer hover:border-sage-green hover:shadow-md transition-all';
        card.innerHTML = `<div class="font-semibold text-gray-800">${topic}</div><div class="text-xs text-gray-500">${subject}</div>`;
        card.onclick = (e) => selectTopic(topic, subject, card);
        grid.appendChild(card);
    });

    topicSelection.appendChild(grid);
}

function selectTopic(topic, subject, cardElement) {
    selectedTopic = topic;
    selectedSubject = subject;

    document.querySelectorAll('#topicSelection .option-card').forEach(card => card.classList.remove('selected', 'border-sage-green'));
    cardElement.classList.add('selected', 'border-sage-green');

    document.getElementById('startButtonSection').style.display = 'block';
    document.getElementById('startLearningButton').disabled = false;
}

// Load questions using Gemma AI
async function loadQuestions() {
    try {
        const questionDisplay = document.getElementById('questionDisplay');
        questionDisplay.innerHTML = `
            <div class="ai-generating py-12 text-center">
                <div class="ai-spinner mb-6 mx-auto"></div>
                <h3 class="text-2xl font-bold text-sage-green mb-2">🤖 Gemma is thinking...</h3>
                <p class="text-gray-600">Creating personalized questions for <b>${selectedTopic}</b></p>
                <p class="text-sm text-gray-400 mt-4 italic">NCERT Syllabus 2025-26 Edition</p>
            </div>
        `;

        // Strictly use Gemma AI Generator
        questions = await aiQuestionReplacer.generateQuestionsForTopic(
            selectedSubject,
            selectedClass,
            selectedTopic,
            5
        );

        if (!questions || questions.length === 0) throw new Error("AI Generation Failed");
    } catch (error) {
        console.error('AI Error:', error);
        document.getElementById('questionDisplay').innerHTML = `<div class="p-8 bg-red-50 text-center rounded-xl border border-red-200"><h3 class="text-xl text-red-600 font-bold">Connection Failed</h3><p>Make sure start_app.bat is running.</p><button onclick="loadQuestions()" class="mt-4 px-6 py-2 bg-sage-green text-white rounded-lg">Retry</button></div>`;
    }
}

async function startQuiz() {
    document.getElementById('selectionSection').style.display = 'none';
    document.getElementById('quizSection').style.display = 'block';

    await loadQuestions();

    if (questions.length > 0) {
        currentQuestionIndex = 0;
        score = 0;
        document.getElementById('scoreDisplay').textContent = '0';
        document.getElementById('totalQuestions').textContent = questions.length;
        displayQuestion();
    }
}

function displayQuestion() {
    const question = questions[currentQuestionIndex];
    const container = document.getElementById('questionDisplay');

    container.innerHTML = `
        <div class="question-card bg-white p-8 rounded-2xl shadow-sm border border-gray-100 fade-in">
            <div class="flex justify-between items-center mb-6">
                <span class="bg-gradient-to-r from-sage-green to-green-600 text-white px-4 py-1 rounded-full text-xs font-bold uppercase tracking-wider">Gemma AI Generated</span>
                <span class="text-sm text-gray-500 font-medium">Class ${selectedClass} • ${selectedSubject}</span>
            </div>
            
            <h3 class="text-2xl font-bold text-gray-800 mb-8 leading-relaxed">${question.question}</h3>
            
            <div class="space-y-4" id="optionsContainer">
                ${question.options.map((option, idx) => `
                    <div class="question-option p-5 border-2 border-gray-100 rounded-2xl cursor-pointer hover:border-sage-green hover:bg-gray-50 transition-all flex items-center group" 
                         onclick="selectOption(this, ${idx})">
                        <div class="w-10 h-10 rounded-full border-2 border-gray-200 flex items-center justify-center mr-4 group-hover:border-sage-green transition-all font-bold text-gray-500">
                            ${String.fromCharCode(65 + idx)}
                        </div>
                        <div class="text-lg text-gray-700">${option.substring(3) || option}</div>
                    </div>
                `).join('')}
            </div>
            
            <div id="feedback" class="mt-8 hidden p-6 rounded-2xl border-2">
                <div class="font-bold text-xl flex items-center mb-3">
                    <span id="feedbackIcon" class="text-2xl mr-3"></span>
                    <span id="feedbackMessage"></span>
                </div>
                <div class="bg-white/50 p-4 rounded-xl text-gray-700 leading-relaxed" id="explanationText"></div>
            </div>
        </div>
    `;

    updateProgress();
}

function selectOption(element, index) {
    if (questions[currentQuestionIndex].userAnswer !== undefined) return;

    const question = questions[currentQuestionIndex];
    const selectedChar = String.fromCharCode(65 + index);
    const isCorrect = selectedChar === question.correct_answer;

    question.userAnswer = index;

    // Highlight choices
    if (isCorrect) {
        element.classList.add('border-green-500', 'bg-green-50');
        element.querySelector('.w-10').classList.add('bg-green-500', 'text-white', 'border-green-500');
        score++;
        document.getElementById('scoreDisplay').textContent = score;
    } else {
        element.classList.add('border-red-500', 'bg-red-50');
        element.querySelector('.w-10').classList.add('bg-red-500', 'text-white', 'border-red-500');

        // Find correct one
        document.querySelectorAll('.question-option').forEach(opt => {
            if (opt.textContent.trim().startsWith(question.correct_answer)) {
                opt.classList.add('border-green-500', 'bg-green-50');
            }
        });
    }

    const feedback = document.getElementById('feedback');
    feedback.classList.remove('hidden');
    feedback.className = `mt-8 p-6 rounded-2xl border-2 ${isCorrect ? 'bg-green-50 border-green-200 text-green-800' : 'bg-red-50 border-red-200 text-red-800'}`;
    document.getElementById('feedbackIcon').textContent = isCorrect ? '🌟' : '💡';
    document.getElementById('feedbackMessage').textContent = isCorrect ? 'Fantastic! Correct Answer.' : `Not quite. The correct answer is ${question.correct_answer}`;
    document.getElementById('explanationText').innerHTML = `<b>Explanation:</b> ${question.explanation}`;

    feedback.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function updateProgress() {
    const current = currentQuestionIndex + 1;
    const total = questions.length;
    const percentage = (current / total) * 100;

    document.getElementById('quizProgress').style.width = `${percentage}%`;
    document.getElementById('currentQuestion').textContent = current;

    document.getElementById('prevButton').style.display = currentQuestionIndex > 0 ? 'block' : 'none';
    document.getElementById('nextButton').style.display = currentQuestionIndex < total - 1 ? 'block' : 'none';
    document.getElementById('submitButton').style.display = currentQuestionIndex === total - 1 ? 'block' : 'none';
}

function nextQuestion() {
    if (currentQuestionIndex < questions.length - 1) {
        currentQuestionIndex++;
        displayQuestion();
    }
}

function previousQuestion() {
    if (currentQuestionIndex > 0) {
        currentQuestionIndex--;
        displayQuestion();
    }
}

function submitQuiz() {
    const percentage = Math.round((score / questions.length) * 100);
    document.getElementById('quizSection').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'block';
    document.getElementById('finalScore').textContent = `${percentage}%`;
}

function populateClasses() {
    const classSelection = document.getElementById('classSelection');
    classSelection.innerHTML = '';
    [6, 7, 8, 9, 10].forEach(num => {
        const card = document.createElement('div');
        card.className = 'option-card group bg-white border-2 border-gray-100 rounded-2xl p-6 text-center cursor-pointer hover:shadow-xl transition-all';
        card.innerHTML = `<div class="text-4xl font-bold text-gray-800 mb-1">${num}</div><div class="text-xs font-semibold text-gray-500 uppercase tracking-widest">Grade</div>`;
        card.onclick = () => selectClass(num, card);
        classSelection.appendChild(card);
    });
}
