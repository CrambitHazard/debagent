"""
Template Generator for Knowledge Duel Agent Web UI
Creates basic HTML templates for Flask app
"""
from pathlib import Path

def create_templates():
    """Create all required HTML templates"""
    templates_dir = Path('templates')
    templates_dir.mkdir(exist_ok=True)
    
    # Base template
    base_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Knowledge Duel Agent{% endblock %}</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        .card {
            background: white;
            border-radius: 10px;
            padding: 30px;
            margin: 20px 0;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        .header h1 {
            font-size: 2.5em;
            margin: 0;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .nav {
            text-align: center;
            margin: 20px 0;
        }
        .nav a {
            color: white;
            text-decoration: none;
            margin: 0 15px;
            padding: 10px 20px;
            border-radius: 5px;
            background: rgba(255,255,255,0.2);
            transition: all 0.3s ease;
        }
        .nav a:hover {
            background: rgba(255,255,255,0.3);
            transform: translateY(-2px);
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }
        input[type="text"], select {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            transition: border-color 0.3s ease;
        }
        input[type="text"]:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 5px;
            font-size: 18px;
            cursor: pointer;
            transition: transform 0.3s ease;
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.2);
        }
        .alert {
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
            font-weight: bold;
        }
        .alert-error {
            background: #ffebee;
            color: #c62828;
            border: 1px solid #ef5350;
        }
        .alert-success {
            background: #e8f5e8;
            color: #2e7d32;
            border: 1px solid #4caf50;
        }
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-ok { background: #4caf50; }
        .status-error { background: #f44336; }
        .debate-turn {
            margin: 20px 0;
            padding: 15px;
            border-left: 4px solid #667eea;
            background: #f8f9fa;
            border-radius: 0 5px 5px 0;
        }
        .speaker {
            font-weight: bold;
            color: #667eea;
            margin-bottom: 8px;
        }
        .synthesis-section {
            margin: 25px 0;
        }
        .synthesis-section h3 {
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 5px;
        }
        .hybrid-idea {
            background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid #9c27b0;
        }
        pre {
            background: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            white-space: pre-wrap;
        }
        .history-item {
            border-bottom: 1px solid #eee;
            padding: 15px 0;
        }
        .history-item:last-child {
            border-bottom: none;
        }
        .footer {
            text-align: center;
            color: rgba(255,255,255,0.8);
            margin-top: 40px;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🥊 Knowledge Duel Agent</h1>
            <p>Generate debates and discover hybrid insights between any two concepts</p>
        </div>
        
        <nav class="nav">
            <a href="{{ url_for('index') }}">New Duel</a>
            <a href="{{ url_for('history') }}">History</a>
            <a href="{{ url_for('project_ideas') }}">Project Ideas</a>
        </nav>
        
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ 'error' if category == 'error' else 'success' }}">
                        {{ message }}
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        {% block content %}{% endblock %}
        
        <div class="footer">
            <p>Powered by OpenRouter API • Generated with ❤️</p>
        </div>
    </div>
</body>
</html>'''
    
    # Index template
    index_template = '''{% extends "base.html" %}

{% block content %}
<div class="card">
    <h2>Start a New Knowledge Duel</h2>
    <p>Enter two concepts to see them debate, then discover hybrid insights and new ideas.</p>
    
    <div style="margin-bottom: 20px;">
        <span class="status-indicator {{ 'status-ok' if connection_ok else 'status-error' }}"></span>
        <strong>API Status:</strong> {{ 'Connected' if connection_ok else 'Disconnected' }}
    </div>
    
    <form method="POST" action="{{ url_for('run_duel') }}">
        <div class="form-group">
            <label for="concept_a">First Concept:</label>
            <input type="text" id="concept_a" name="concept_a" 
                   placeholder="e.g., Machine learning, Fire magic, Democracy..." required>
        </div>
        
        <div class="form-group">
            <label for="concept_b">Second Concept:</label>
            <input type="text" id="concept_b" name="concept_b" 
                   placeholder="e.g., Traditional statistics, Ice magic, Autocracy..." required>
        </div>
        
        <div class="form-group">
            <label for="mode">Debate Mode:</label>
            <select id="mode" name="mode">
                <option value="serious">Serious (Academic debate)</option>
                <option value="creative">Creative (Roleplay duel)</option>
            </select>
        </div>
        
        <div class="form-group">
            <label for="turns">Number of turns per side:</label>
            <select id="turns" name="turns">
                <option value="2">2 (Quick)</option>
                <option value="3">3 (Short)</option>
                <option value="4" selected>4 (Standard)</option>
                <option value="5">5 (Extended)</option>
                <option value="6">6 (Long)</option>
            </select>
        </div>
        
        <button type="submit" class="btn">🚀 Start Duel</button>
    </form>
</div>

<div class="card">
    <h3>💡 Example Duels</h3>
    <p><strong>Serious mode:</strong> "Quantum computing" vs "Classical algorithms"</p>
    <p><strong>Creative mode:</strong> "Fire elemental magic" vs "Time manipulation powers"</p>
    <p><strong>Cross-domain:</strong> "Buddhist meditation" vs "Machine learning optimization"</p>
</div>
{% endblock %}'''
    
    # Results template
    results_template = '''{% extends "base.html" %}

{% block title %}Duel Results - {{ debate.concept_a }} vs {{ debate.concept_b }}{% endblock %}

{% block content %}
<div class="card">
    <h2>🥊 {{ debate.concept_a }} vs {{ debate.concept_b }}</h2>
    <p><strong>Mode:</strong> {{ debate.mode.title() }} | <strong>Generated:</strong> {{ debate.timestamp.strftime('%Y-%m-%d %H:%M:%S') }}</p>
    
    <h3>Debate Transcript</h3>
    {% for turn in debate.turns %}
        <div class="debate-turn">
            <div class="speaker">
                {{ turn.speaker }} ({{ debate.concept_a if turn.speaker == 'A' else debate.concept_b }}):
            </div>
            <div>{{ turn.content }}</div>
        </div>
    {% endfor %}
</div>

{% if synthesis %}
<div class="card">
    <h2>🔬 Synthesis Analysis</h2>
    
    <div class="synthesis-section">
        <h3>🤝 Overlaps & Common Ground</h3>
        <ul>
            {% for overlap in synthesis.overlaps %}
                <li>{{ overlap }}</li>
            {% endfor %}
        </ul>
    </div>
    
    <div class="synthesis-section">
        <h3>⚔️ Key Conflicts & Tensions</h3>
        <ul>
            {% for conflict in synthesis.conflicts %}
                <li>{{ conflict }}</li>
            {% endfor %}
        </ul>
    </div>
    
    <div class="synthesis-section">
        <h3>💡 Hybrid Ideas & Combinations</h3>
        {% for idea in synthesis.hybrid_ideas %}
            <div class="hybrid-idea">
                <strong>{{ loop.index }}.</strong> {{ idea }}
            </div>
        {% endfor %}
    </div>
    
    <div class="synthesis-section">
        <h3>📝 Summary</h3>
        <p>{{ synthesis.summary }}</p>
    </div>
</div>
{% endif %}

{% if saved_path %}
<div class="card">
    <h3>💾 Saved Results</h3>
    <p>Complete duel saved to: <code>{{ saved_path }}</code></p>
    <p>Hybrid ideas have been added to your Project Ideas collection.</p>
</div>
{% endif %}

<div class="card" style="text-align: center;">
    <a href="{{ url_for('index') }}" class="btn">🔄 Start Another Duel</a>
    <a href="{{ url_for('history') }}" class="btn" style="margin-left: 10px;">📚 View History</a>
</div>
{% endblock %}'''
    
    # History template
    history_template = '''{% extends "base.html" %}

{% block title %}Duel History{% endblock %}

{% block content %}
<div class="card">
    <h2>📚 Duel History</h2>
    
    {% if duels %}
        <p>Found {{ duels|length }} saved duels:</p>
        
        {% for duel in duels %}
            <div class="history-item">
                <h4>{{ duel.concepts }}</h4>
                <p><strong>Date:</strong> {{ duel.date }} {{ duel.time }} | <strong>Size:</strong> {{ "%.1f"|format(duel.size / 1024) }}KB</p>
                <p><strong>File:</strong> <code>{{ duel.filename }}</code></p>
            </div>
        {% endfor %}
    {% else %}
        <p>No saved duels found. <a href="{{ url_for('index') }}">Start your first duel!</a></p>
    {% endif %}
</div>
{% endblock %}'''
    
    # Project ideas template
    project_ideas_template = '''{% extends "base.html" %}

{% block title %}Project Ideas{% endblock %}

{% block content %}
<div class="card">
    <h2>💡 Project Ideas from Duels</h2>
    <p>Hybrid concepts and insights discovered through knowledge duels:</p>
    
    <pre>{{ content }}</pre>
</div>
{% endblock %}'''
    
    # Error template
    error_template = '''{% extends "base.html" %}

{% block title %}Error {{ error_code }}{% endblock %}

{% block content %}
<div class="card" style="text-align: center;">
    <h2>❌ Error {{ error_code }}</h2>
    <p>{{ error_message }}</p>
    <a href="{{ url_for('index') }}" class="btn">🏠 Go Home</a>
</div>
{% endblock %}'''
    
    # Write all templates
    templates = {
        'base.html': base_template,
        'index.html': index_template,
        'results.html': results_template,
        'history.html': history_template,
        'project_ideas.html': project_ideas_template,
        'error.html': error_template
    }
    
    for filename, content in templates.items():
        filepath = templates_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ Created {filepath}")
    
    print(f"✓ All templates created in {templates_dir}")


if __name__ == "__main__":
    create_templates()
