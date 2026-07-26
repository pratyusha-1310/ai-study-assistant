// Global Application State
const state = {
    activeTab: 'upload',
    currentDocument: null,
    quiz: {
        questions: [],
        currentIndex: 0,
        score: 0,
        selectedOption: null,
        answered: false
    },
    exam: {
        data: null,
        activeSegment: 'summary'
    }
};

// API Base URL (empty for relative calls to host)
const API_URL = '';

// DOM Elements
const docStatusCard = document.getElementById('doc-status-card');
const statusDot = document.getElementById('status-dot');
const statusText = document.getElementById('status-text');
const statusDetails = document.getElementById('status-details');
const pageTitle = document.getElementById('page-title');
const loadingOverlay = document.getElementById('loading-overlay');
const loadingText = document.getElementById('loading-text');

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initUpload();
    initChat();
    initSummary();
    initQuiz();
    initExamMode();
});

// Loading Overlay Helpers
function showLoading(message = 'Processing...') {
    loadingText.innerText = message;
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

// 1. Navigation & Tab Control
function initNavigation() {
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');
    
    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            
            // Check if document is loaded before allowing other tabs
            if (targetTab !== 'upload' && !state.currentDocument) {
                alert('Please upload and process a PDF study material first!');
                return;
            }
            
            // Update active buttons
            navButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Update active panels
            tabPanels.forEach(panel => panel.classList.remove('active'));
            document.getElementById(`panel-${targetTab}`).classList.add('active');
            
            state.activeTab = targetTab;
            
            // Update Header Title
            const titleMap = {
                upload: 'Upload Study Materials',
                chat: 'Chat Q&A Assistant',
                summary: 'Structured Study Notes',
                quiz: 'Interactive Practice Quiz',
                exam: 'Exam Preparation Workspace'
            };
            pageTitle.innerText = titleMap[targetTab];
        });
    });
}

// Update Document Card Details
function updateDocumentStatus(doc) {
    state.currentDocument = doc;
    if (doc) {
        statusDot.className = 'status-dot online';
        statusText.innerText = 'Material Active';
        statusDetails.innerHTML = `
            <strong>File:</strong> ${doc.filename}<br>
            <strong>Chunck count:</strong> ${doc.chunk_count}
        `;
    } else {
        statusDot.className = 'status-dot offline';
        statusText.innerText = 'No Material Loaded';
        statusDetails.innerText = 'Upload a PDF document to begin studying.';
    }
}

// 2. Upload Document logic
function initUpload() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const progressContainer = document.getElementById('upload-progress-container');
    const progressBar = document.getElementById('upload-progress-bar');
    const percentText = document.getElementById('upload-percent');
    const filenameText = document.getElementById('uploading-file-name');

    // Click drop zone triggers file selector
    dropZone.addEventListener('click', () => fileInput.click());
    
    // Drag & Drop events
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileUpload(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (fileInput.files.length > 0) {
            handleFileUpload(fileInput.files[0]);
        }
    });
}

async function handleFileUpload(file) {
    if (!file.name.endsWith('.pdf')) {
        alert('Please choose a valid PDF file.');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    // UI states
    const progressContainer = document.getElementById('upload-progress-container');
    const progressBar = document.getElementById('upload-progress-bar');
    const percentText = document.getElementById('upload-percent');
    const filenameText = document.getElementById('uploading-file-name');
    
    progressContainer.style.display = 'block';
    filenameText.innerText = `Processing: ${file.name}`;
    progressBar.style.width = '20%';
    percentText.innerText = '20%';
    
    showLoading('Parsing text from PDF and compiling vector store...');
    
    try {
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Upload failed');
        }
        
        const data = await response.json();
        
        progressBar.style.width = '100%';
        percentText.innerText = '100%';
        
        // Save state
        updateDocumentStatus({
            filename: data.filename,
            chunk_count: data.chunk_count
        });
        
        alert('Document uploaded and indexed successfully! You can now access Q&A, Summaries, Quizzes, and Exam Mode.');
        
        // Auto navigate to Chat
        setTimeout(() => {
            document.querySelector('[data-tab="chat"]').click();
        }, 800);
        
    } catch (error) {
        console.error(error);
        alert(`Error uploading document: ${error.message}`);
        progressContainer.style.display = 'none';
    } finally {
        hideLoading();
    }
}

// 3. Chat Q&A logic
function initChat() {
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const question = chatInput.value.trim();
        if (!question) return;
        
        // Append user message
        appendChatMessage('user', question);
        chatInput.value = '';
        
        // Append assistant typing message
        const typingId = appendChatTyping();
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        try {
            const response = await fetch(`${API_URL}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question })
            });
            
            if (!response.ok) throw new Error('API server returned error');
            
            const data = await response.json();
            
            // Remove typing bubble
            removeChatTyping(typingId);
            
            // Append assistant answer
            appendChatMessage('assistant', data.answer, data.sources);
            
        } catch (error) {
            console.error(error);
            removeChatTyping(typingId);
            appendChatMessage('assistant', `Failed to retrieve answers: ${error.message}`);
        }
        
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });
}

function appendChatMessage(sender, text, sources = []) {
    const chatMessages = document.getElementById('chat-messages');
    const msgElement = document.createElement('div');
    msgElement.className = `message ${sender}`;
    
    const avatarIcon = sender === 'assistant' ? 'fa-robot' : 'fa-user';
    
    // Parse markdown content
    let parsedContent = marked.parse(text);
    
    let sourcesHtml = '';
    if (sources && sources.length > 0) {
        const uniqueId = `source-${Date.now()}-${Math.floor(Math.random() * 1000)}`;
        sourcesHtml = `
            <div class="sources-container">
                <button class="source-toggle" onclick="toggleSources('${uniqueId}')">
                    <i class="fa-solid fa-chevron-down"></i> View retrieved context citations (${sources.length})
                </button>
                <div class="sources-list" id="${uniqueId}" style="display: none;">
                    ${sources.map((src, idx) => `
                        <div class="source-item">
                            <strong>[Citation ${idx + 1} - ${src.metadata?.source || 'Doc'}]</strong><br>
                            ${escapeHtml(src.page_content)}
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    msgElement.innerHTML = `
        <div class="avatar"><i class="fa-solid ${avatarIcon}"></i></div>
        <div class="msg-bubble">
            ${parsedContent}
            ${sourcesHtml}
        </div>
    `;
    
    chatMessages.appendChild(msgElement);
}

function appendChatTyping() {
    const chatMessages = document.getElementById('chat-messages');
    const id = `typing-${Date.now()}`;
    const msgElement = document.createElement('div');
    msgElement.className = 'message assistant';
    msgElement.id = id;
    
    msgElement.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="msg-bubble">
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(msgElement);
    return id;
}

function removeChatTyping(id) {
    const bubble = document.getElementById(id);
    if (bubble) bubble.remove();
}

function toggleSources(id) {
    const list = document.getElementById(id);
    const toggleBtn = list.previousElementSibling;
    if (list.style.display === 'none') {
        list.style.display = 'flex';
        toggleBtn.querySelector('i').className = 'fa-solid fa-chevron-up';
    } else {
        list.style.display = 'none';
        toggleBtn.querySelector('i').className = 'fa-solid fa-chevron-down';
    }
}

// 4. Summaries logic
function initSummary() {
    const generateBtn = document.getElementById('generate-summary-btn');
    const focusInput = document.getElementById('summary-focus');
    const emptyState = document.getElementById('summary-empty-state');
    const resultsContainer = document.getElementById('summary-results-container');
    const notesContent = document.getElementById('notes-content');
    const conceptsList = document.getElementById('concepts-list');

    generateBtn.addEventListener('click', async () => {
        const focusArea = focusInput.value.trim();
        showLoading('Generating detailed study notes...');
        
        try {
            const response = await fetch(`${API_URL}/summary`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ focus_area: focusArea || null })
            });
            
            if (!response.ok) throw new Error('Failed to generate summary');
            
            const data = await response.json();
            
            notesContent.innerHTML = marked.parse(data.summary);
            
            // Build concepts
            conceptsList.innerHTML = data.key_concepts.map(concept => `
                <span class="concept-badge">
                    <i class="fa-solid fa-lightbulb"></i> ${escapeHtml(concept)}
                </span>
            `).join('');
            
            emptyState.style.display = 'none';
            resultsContainer.style.display = 'block';
            
        } catch (error) {
            console.error(error);
            alert(`Error generating summary: ${error.message}`);
        } finally {
            hideLoading();
        }
    });
}

// 5. Practice Quiz logic
function initQuiz() {
    const startBtn = document.getElementById('start-quiz-btn');
    const initCard = document.getElementById('quiz-init-card');
    const playerCard = document.getElementById('quiz-player-card');
    const resultCard = document.getElementById('quiz-result-card');
    const restartBtn = document.getElementById('restart-quiz-btn');
    const nextBtn = document.getElementById('next-question-btn');
    
    startBtn.addEventListener('click', startQuizFlow);
    restartBtn.addEventListener('click', () => {
        resultCard.style.display = 'none';
        initCard.style.display = 'flex';
    });
    
    nextBtn.addEventListener('click', handleNextQuestion);
}

async function startQuizFlow() {
    const initCard = document.getElementById('quiz-init-card');
    const playerCard = document.getElementById('quiz-player-card');
    
    showLoading('Generating 10 custom MCQs from documents...');
    
    try {
        const response = await fetch(`${API_URL}/quiz`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        if (!response.ok) throw new Error('Failed to generate quiz');
        
        const data = await response.json();
        
        if (!data.quiz || data.quiz.length === 0) {
            throw new Error('Vectorstore is empty or quiz generator returned empty set.');
        }
        
        // Set state
        state.quiz.questions = data.quiz;
        state.quiz.currentIndex = 0;
        state.quiz.score = 0;
        state.quiz.answered = false;
        state.quiz.selectedOption = null;
        
        initCard.style.display = 'none';
        playerCard.style.display = 'block';
        
        renderQuizQuestion();
        
    } catch (error) {
        console.error(error);
        alert(`Error starting quiz: ${error.message}`);
    } finally {
        hideLoading();
    }
}

function renderQuizQuestion() {
    const qIndex = state.quiz.currentIndex;
    const q = state.quiz.questions[qIndex];
    
    state.quiz.answered = false;
    state.quiz.selectedOption = null;
    
    // UI elements
    document.getElementById('quiz-question-num').innerText = `Question ${qIndex + 1} of ${state.quiz.questions.length}`;
    document.getElementById('quiz-current-score').innerText = `Score: ${state.quiz.score}/${qIndex}`;
    document.getElementById('quiz-question-text').innerText = q.question_text;
    
    const optionsContainer = document.getElementById('quiz-options-container');
    optionsContainer.innerHTML = q.options.map(opt => `
        <button class="option-btn" data-key="${opt.key}">
            <span class="option-key">${opt.key}</span>
            <span class="option-text">${escapeHtml(opt.text)}</span>
        </button>
    `).join('');
    
    // Hide feedback card
    document.getElementById('quiz-feedback-card').style.display = 'none';
    
    // Reset next button
    const nextBtn = document.getElementById('next-question-btn');
    nextBtn.innerText = qIndex === state.quiz.questions.length - 1 ? 'Finish Quiz' : 'Next Question';
    nextBtn.style.display = 'none'; // hide until option is selected
    
    // Attach selection listener
    const optionButtons = optionsContainer.querySelectorAll('.option-btn');
    optionButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            if (state.quiz.answered) return;
            handleOptionSelect(btn.getAttribute('data-key'), optionButtons);
        });
    });
}

function handleOptionSelect(selectedKey, buttons) {
    state.quiz.answered = true;
    state.quiz.selectedOption = selectedKey;
    
    const q = state.quiz.questions[state.quiz.currentIndex];
    const isCorrect = selectedKey === q.correct_option;
    
    if (isCorrect) {
        state.quiz.score++;
    }
    
    // Highlight options
    buttons.forEach(btn => {
        btn.disabled = true;
        const key = btn.getAttribute('data-key');
        if (key === q.correct_option) {
            btn.classList.add('correct');
        } else if (key === selectedKey) {
            btn.classList.add('incorrect');
        }
    });
    
    // Display feedback
    const feedbackCard = document.getElementById('quiz-feedback-card');
    const feedbackIcon = document.getElementById('feedback-icon');
    const feedbackTitle = document.getElementById('feedback-title');
    const feedbackExp = document.getElementById('feedback-explanation');
    
    feedbackCard.className = isCorrect ? 'feedback-card correct-feedback' : 'feedback-card incorrect-feedback';
    feedbackIcon.className = isCorrect ? 'fa-solid fa-circle-check' : 'fa-solid fa-circle-xmark';
    feedbackTitle.innerText = isCorrect ? 'Correct!' : `Incorrect (Correct Option: ${q.correct_option})`;
    feedbackExp.innerText = q.explanation;
    
    feedbackCard.style.display = 'block';
    
    // Update score indicator
    document.getElementById('quiz-current-score').innerText = `Score: ${state.quiz.score}/${state.quiz.currentIndex + 1}`;
    
    // Show next button
    document.getElementById('next-question-btn').style.display = 'block';
}

function handleNextQuestion() {
    state.quiz.currentIndex++;
    if (state.quiz.currentIndex < state.quiz.questions.length) {
        renderQuizQuestion();
    } else {
        // Quiz completed
        document.getElementById('quiz-player-card').style.display = 'none';
        
        const resultCard = document.getElementById('quiz-result-card');
        document.getElementById('final-score-text').innerText = state.quiz.score;
        
        const ratingText = document.getElementById('score-rating-text');
        if (state.quiz.score >= 8) {
            ratingText.innerText = 'Excellent job! You have fully mastered this content.';
        } else if (state.quiz.score >= 5) {
            ratingText.innerText = 'Good attempt. Review the summary sheets and try again.';
        } else {
            ratingText.innerText = 'Keep practicing. Re-read the upload pages and retake the quiz.';
        }
        
        resultCard.style.display = 'flex';
    }
}

// 6. Exam Prep Mode (LangGraph Workflow)
function initExamMode() {
    const startBtn = document.getElementById('start-exam-btn');
    const focusInput = document.getElementById('exam-focus');
    const initCard = document.getElementById('exam-init-card');
    const resultsContainer = document.getElementById('exam-results-container');
    const resetBtn = document.getElementById('reset-exam-btn');
    const downloadBtn = document.getElementById('download-guide-btn');
    
    startBtn.addEventListener('click', async () => {
        const focusArea = focusInput.value.trim();
        showLoading('Executing LangGraph Exam Workflow Node-by-Node...');
        
        try {
            const response = await fetch(`${API_URL}/exam-mode`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ focus_area: focusArea || null })
            });
            
            if (!response.ok) throw new Error('LangGraph workflow failed');
            
            const data = await response.json();
            state.exam.data = data;
            
            initCard.style.display = 'none';
            resultsContainer.style.display = 'block';
            
            // Render all segment components
            renderExamSummary();
            renderExamTopics();
            renderExamChecklist();
            renderExamQuiz();
            renderExamShorts();
            
            // Set first segment active
            switchExamSegment('summary');
            
        } catch (error) {
            console.error(error);
            alert(`Error compiling exam package: ${error.message}`);
        } finally {
            hideLoading();
        }
    });
    
    resetBtn.addEventListener('click', () => {
        resultsContainer.style.display = 'none';
        initCard.style.display = 'flex';
    });
    
    downloadBtn.addEventListener('click', () => {
        if (!state.exam.data) return;
        downloadBlob(
            state.exam.data.study_guide_markdown,
            'AI_Study_Assistant_Exam_Prep_Guide.md',
            'text/markdown'
        );
    });
    
    // Exam Sub-Navigation Segment Tabs
    const segmentButtons = document.querySelectorAll('.exam-tab-btn');
    segmentButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetSegment = btn.getAttribute('data-segment');
            segmentButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            switchExamSegment(targetSegment);
        });
    });
}

function switchExamSegment(segmentKey) {
    state.exam.activeSegment = segmentKey;
    const segments = document.querySelectorAll('.exam-segment');
    segments.forEach(seg => seg.classList.remove('active'));
    document.getElementById(`segment-${segmentKey}`).classList.add('active');
}

function renderExamSummary() {
    const element = document.getElementById('exam-summary-text');
    element.innerHTML = marked.parse(state.exam.data.chapter_summary);
}

function renderExamTopics() {
    const container = document.getElementById('exam-topics-list');
    container.innerHTML = state.exam.data.important_topics.map(topic => {
        let title = topic;
        let desc = '';
        if (topic.includes(':')) {
            const parts = topic.split(':');
            title = parts[0];
            desc = parts.slice(1).join(':');
        }
        return `
            <div class="topic-box">
                <h4>${escapeHtml(title)}</h4>
                <p>${escapeHtml(desc)}</p>
            </div>
        `;
    }).join('');
}

function renderExamChecklist() {
    const container = document.getElementById('exam-checklist-items');
    container.innerHTML = state.exam.data.revision_checklist.map((item, idx) => `
        <label class="checklist-item" id="chk-lbl-${idx}">
            <input type="checkbox" onchange="toggleChecklistItem(this, ${idx})">
            <span>${escapeHtml(item)}</span>
        </label>
    `).join('');
}

function toggleChecklistItem(checkbox, index) {
    const label = document.getElementById(`chk-lbl-${index}`);
    if (checkbox.checked) {
        label.classList.add('checked');
    } else {
        label.classList.remove('checked');
    }
}

function renderExamQuiz() {
    const container = document.getElementById('exam-mcq-list');
    container.innerHTML = state.exam.data.quiz.map((q, idx) => {
        const detailsId = `reveal-quiz-${idx}`;
        return `
            <div class="exam-mcq-box">
                <h4>Q${idx + 1}: ${escapeHtml(q.question_text)}</h4>
                <div class="exam-mcq-options">
                    ${q.options.map(opt => `
                        <div class="exam-mcq-opt ${opt.key === q.correct_option ? 'correct' : ''}">
                            <strong>${opt.key}.</strong> ${escapeHtml(opt.text)}
                        </div>
                    `).join('')}
                </div>
                <button class="reveal-btn" onclick="toggleRevealBox('${detailsId}')">
                    <i class="fa-solid fa-eye"></i> Show Answer Explanation
                </button>
                <div class="reveal-content" id="${detailsId}" style="display: none;">
                    <strong>Correct Option: ${q.correct_option}</strong><br>
                    ${escapeHtml(q.explanation)}
                </div>
            </div>
        `;
    }).join('');
}

function renderExamShorts() {
    const container = document.getElementById('exam-short-list');
    container.innerHTML = state.exam.data.short_questions.map((q, idx) => {
        const detailsId = `reveal-short-${idx}`;
        return `
            <div class="exam-short-box">
                <h4>Q${idx + 1}: ${escapeHtml(q.question)}</h4>
                <button class="reveal-btn" onclick="toggleRevealBox('${detailsId}')">
                    <i class="fa-solid fa-eye"></i> Show Answer Outline
                </button>
                <div class="reveal-content" id="${detailsId}" style="display: none;">
                    <strong>Key Points / Outline:</strong><br>
                    ${escapeHtml(q.suggested_answer_outline)}
                </div>
            </div>
        `;
    }).join('');
}

function toggleRevealBox(id) {
    const box = document.getElementById(id);
    const btn = box.previousElementSibling;
    if (box.style.display === 'none') {
        box.style.display = 'block';
        btn.innerHTML = '<i class="fa-solid fa-eye-slash"></i> Hide Answer';
    } else {
        box.style.display = 'none';
        btn.innerHTML = '<i class="fa-solid fa-eye"></i> Show Answer';
    }
}

// 7. Utility Helpers
function escapeHtml(text) {
    if (!text) return '';
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function downloadBlob(content, filename, contentType) {
    const blob = new Blob([content], { type: contentType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}
