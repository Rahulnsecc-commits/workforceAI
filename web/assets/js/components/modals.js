/**
 * Modal components
 */

const Modals = {
    /**
     * Show explanation modal
     */
    showExplanation(explanation) {
        const modal = document.getElementById('explain-modal');
        const content = document.getElementById('explanation-content');
        
        if (!modal || !content) return;
        
        let html = '<div class="explanation-section">';
        
        // Top reasons
        if (explanation.top_reasons) {
            html += '<h4>Why this shift?</h4>';
            explanation.top_reasons.forEach(reason => {
                html += `
                    <div class="reason-item">
                        <div class="reason-code">${reason.code}</div>
                        <div>${reason.text}</div>
                        <div class="reason-priority">Priority: ${reason.priority}/10</div>
                    </div>
                `;
            });
        }
        
        // Tradeoffs
        if (explanation.tradeoffs && explanation.tradeoffs.length > 0) {
            html += '<h4>Trade-offs</h4>';
            explanation.tradeoffs.forEach(tradeoff => {
                html += `<div class="reason-item">${tradeoff.text}</div>`;
            });
        }
        
        // Citations
        if (explanation.citations && explanation.citations.length > 0) {
            html += '<h4>Policy Citations</h4>';
            explanation.citations.forEach(citation => {
                html += `
                    <div class="citation">
                        📄 ${citation.policy_doc_id} - Page ${citation.page}
                        ${citation.excerpt ? '<br><em>' + citation.excerpt + '</em>' : ''}
                    </div>
                `;
            });
        }
        
        // Summary
        if (explanation.summary) {
            html += `<p style="margin-top: 20px; font-style: italic;">${explanation.summary}</p>`;
        }
        
        html += '</div>';
        content.innerHTML = html;
        
        modal.classList.remove('hidden');
    },
    
    /**
     * Hide modal
     */
    hideModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('hidden');
        }
    },
    
    /**
     * Initialize modal close buttons
     */
    init() {
        // Close buttons
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', () => {
                btn.closest('.modal').classList.add('hidden');
            });
        });
        
        // Click outside to close
        document.querySelectorAll('.modal').forEach(modal => {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    modal.classList.add('hidden');
                }
            });
        });
    }
};
