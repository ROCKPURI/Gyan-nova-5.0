
/**
 * FastAIQuestionLoader
 * Optimized for local NCERT database and instant loading.
 */

class FastAIQuestionLoader {
    constructor() {
        this.aiBackendUrl = 'http://localhost:8080';
    }

    get questionBank() {
        return window.CONTENT_DATABASE || null;
    }

    async generateQuestionsForTopic(subject, grade, topic, numQuestions = 5) {
        console.log(`🔍 Searching local database for ${topic}...`);

        const localQuestions = this.getQuestionsFromLocalDB(subject, grade, topic, numQuestions);
        if (localQuestions.length > 0) {
            console.log(`✅ Found ${localQuestions.length} questions in local NCERT database!`);
            return localQuestions;
        }

        console.log('📝 Using built-in templates');
        return this.getBuiltInQuestions(subject, grade, topic, numQuestions);
    }

    getQuestionsFromLocalDB(subject, grade, topic, numQuestions) {
        const bank = this.questionBank;
        if (!bank) return [];

        const subjKey = subject.toLowerCase().replace(' ', '_');
        const classKey = `class_${grade}`;

        const subjectData = bank[subjKey];
        if (!subjectData || !subjectData[classKey]) return [];

        const problems = subjectData[classKey].problems || [];

        // Filter by topic if possible
        let relevant = problems.filter(p =>
        (p.topic && (p.topic.toLowerCase().includes(topic.toLowerCase()) ||
            topic.toLowerCase().includes(p.topic.toLowerCase())))
        );

        // If no relevant found, just take any from this subject/class
        const source = relevant.length > 0 ? relevant : problems;

        // Shuffle source to get variety
        const shuffled = [...source].sort(() => 0.5 - Math.random());

        return shuffled.slice(0, numQuestions).map((q, index) =>
            this.formatQuestion(q, index, topic, grade)
        );
    }

    formatQuestion(q, index, topic, grade) {
        let correctAnswer = q.correct_answer || q.correctAnswer || q.answer || 'A';
        if (typeof correctAnswer === 'string' && correctAnswer.length > 0) {
            correctAnswer = correctAnswer.trim().charAt(0).toUpperCase();
        }

        const isMCQ = q.options && q.options.length > 0;

        return {
            id: q.id || `q_${index}`,
            question: q.question || q.text || `Question about ${topic}`,
            options: q.options || [],
            correct_answer: correctAnswer,
            explanation: q.explanation || q.solution || q.answer || `This relates to ${topic}.`,
            topic: topic,
            grade: grade,
            difficulty: q.difficulty || 'medium',
            type: isMCQ ? 'MCQ' : 'TEXT',
            userAnswer: null
        };
    }

    getBuiltInQuestions(subject, grade, topic, num) {
        const questionTemplates = this.getQuestionTemplatesBySubject(subject);
        const questions = [];

        for (let i = 0; i < num; i++) {
            const template = questionTemplates[i % questionTemplates.length];
            questions.push({
                question: template.question.replace('{topic}', topic),
                options: template.options,
                correct_answer: template.correctAnswer,
                explanation: template.explanation.replace('{topic}', topic),
                topic: topic,
                grade: grade,
                difficulty: 'medium',
                type: 'MCQ',
                userAnswer: null
            });
        }
        return questions;
    }

    getQuestionTemplatesBySubject(subject) {
        const templates = {
            'Mathematics': [
                {
                    question: 'What is the fundamental concept in {topic}?',
                    options: ['A) Addition and subtraction', 'B) Multiplication and division', 'C) Problem solving approach', 'D) Formula application'],
                    correctAnswer: 'C',
                    explanation: '{topic} primarily focuses on problem solving approach and understanding core concepts.'
                },
                {
                    question: 'Which method is most commonly used in {topic}?',
                    options: ['A) Direct calculation', 'B) Step-by-step method', 'C) Estimation', 'D) Trial and error'],
                    correctAnswer: 'B',
                    explanation: 'Step-by-step method helps in understanding {topic} better.'
                }
            ],
            'Science': [
                {
                    question: 'What is the main concept of {topic}?',
                    options: ['A) Observation and experimentation', 'B) Memorization', 'C) Calculation', 'D) Guessing'],
                    correctAnswer: 'A',
                    explanation: '{topic} is based on observation and experimentation.'
                }
            ],
            'default': [
                {
                    question: 'What is {topic}?',
                    options: ['A) A fundamental concept', 'B) An advanced topic', 'C) A simple idea', 'D) A complex theory'],
                    correctAnswer: 'A',
                    explanation: '{topic} is a fundamental concept in this subject.'
                }
            ]
        };
        return templates[subject] || templates['default'];
    }
}

// Create global instance
const aiQuestionReplacer = new FastAIQuestionLoader();
console.log('✅ Fast AI Question Loader initialized (Static Local Version)!');
