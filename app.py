"""
Flask Web UI for Knowledge Duel Agent
Simple web interface for running concept debates
"""
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from pathlib import Path

from llm_client import get_llm_client
from debate import DebateEngine, DebateConfig
from synthesis import SynthesisEngine  
from storage import DuelStorage


# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Initialize components
try:
    llm_client = get_llm_client()
    debate_engine = DebateEngine(llm_client)
    synthesis_engine = SynthesisEngine(llm_client)
    storage = DuelStorage()
    
    # Test connection on startup
    connection_ok = llm_client.test_connection()
    if not connection_ok:
        print("⚠️  Warning: LLM API connection failed during startup")
    
except Exception as e:
    print(f"❌ Error initializing components: {e}")
    llm_client = None
    debate_engine = None
    synthesis_engine = None
    storage = None
    connection_ok = False


@app.route('/')
def index():
    """Main page with input form"""
    return render_template('index.html', connection_ok=connection_ok)


@app.route('/duel', methods=['POST'])
def run_duel():
    """Run a knowledge duel"""
    if not debate_engine or not synthesis_engine:
        flash('Service unavailable - check API configuration', 'error')
        return redirect(url_for('index'))
    
    try:
        # Get form data
        concept_a = request.form.get('concept_a', '').strip()
        concept_b = request.form.get('concept_b', '').strip()
        mode = request.form.get('mode', 'serious')
        turns = int(request.form.get('turns', 4))
        
        # Validate input
        if not concept_a or not concept_b:
            flash('Both concepts are required', 'error')
            return redirect(url_for('index'))
        
        if turns < 1 or turns > 20:
            flash('Number of turns must be between 1 and 20', 'error')
            return redirect(url_for('index'))
        
        # Configure debate
        config = DebateConfig(
            mode=mode,
            turns=turns,
            temperature=0.7
        )
        
        # Generate debate
        debate = debate_engine.generate_debate(concept_a, concept_b, config)
        
        # Generate synthesis
        synthesis = synthesis_engine.synthesize_debate(debate)
        
        # Save results
        saved_path = None
        if storage:
            try:
                saved_path = storage.save_complete_duel(debate, synthesis)
            except Exception as e:
                print(f"Warning: Failed to save duel: {e}")
        
        return render_template(
            'results.html',
            debate=debate,
            synthesis=synthesis,
            saved_path=saved_path
        )
        
    except Exception as e:
        flash(f'Error generating duel: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/history')
def history():
    """Show saved duels history"""
    if not storage:
        flash('Storage unavailable', 'error')
        return redirect(url_for('index'))
    
    try:
        duels = storage.list_saved_duels()
        return render_template('history.html', duels=duels)
    except Exception as e:
        flash(f'Error loading history: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/project-ideas')
def project_ideas():
    """Show project ideas summary"""
    if not storage:
        flash('Storage unavailable', 'error')
        return redirect(url_for('index'))
    
    try:
        ideas_content = storage.get_project_ideas_summary()
        return render_template('project_ideas.html', content=ideas_content)
    except Exception as e:
        flash(f'Error loading project ideas: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/api/status')
def api_status():
    """API endpoint for checking service status"""
    return jsonify({
        'status': 'ok' if connection_ok else 'error',
        'llm_available': llm_client is not None,
        'storage_available': storage is not None,
        'timestamp': datetime.now().isoformat()
    })


@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', 
                         error_code=404, 
                         error_message="Page not found"), 404


@app.errorhandler(500) 
def internal_error(error):
    return render_template('error.html',
                         error_code=500,
                         error_message="Internal server error"), 500


# Template functions
@app.template_filter('markdown_to_html')
def markdown_to_html(text):
    """Simple markdown to HTML conversion for templates"""
    # Basic markdown formatting
    lines = text.split('\n')
    html_lines = []
    
    for line in lines:
        line = line.strip()
        if line.startswith('# '):
            html_lines.append(f'<h1>{line[2:]}</h1>')
        elif line.startswith('## '):
            html_lines.append(f'<h2>{line[3:]}</h2>')
        elif line.startswith('### '):
            html_lines.append(f'<h3>{line[4:]}</h3>')
        elif line.startswith('- '):
            html_lines.append(f'<li>{line[2:]}</li>')
        elif line.startswith('**') and line.endswith('**'):
            html_lines.append(f'<strong>{line[2:-2]}</strong>')
        elif line == '---':
            html_lines.append('<hr>')
        elif line:
            html_lines.append(f'<p>{line}</p>')
        else:
            html_lines.append('<br>')
    
    return '\n'.join(html_lines)


if __name__ == '__main__':
    # Create templates directory and basic templates if they don't exist
    templates_dir = Path('templates')
    templates_dir.mkdir(exist_ok=True)
    
    # Check if templates exist
    required_templates = ['index.html', 'results.html', 'history.html', 'project_ideas.html', 'error.html']
    missing_templates = [t for t in required_templates if not (templates_dir / t).exists()]
    
    if missing_templates:
        print(f"⚠️  Missing templates: {missing_templates}")
        print("   Run: python create_templates.py to generate them")
    
    # Run development server
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    
    print(f"🚀 Starting Knowledge Duel Agent Web UI on port {port}")
    print(f"   Debug mode: {debug_mode}")
    print(f"   API Status: {'✓' if connection_ok else '✗'}")
    
    app.run(debug=debug_mode, port=port, host='0.0.0.0')
