# Knowledge Duel Agent

Generate **realistic, engaging debates** with **logical fallacies** and discover hybrid insights between any two concepts using AI.

## 🔥 New Features!

- **📝 Longer, Realistic Turns**: Each turn now contains **4-6 sentences** instead of 1-2
- **🧠 Real Debate Tactics**: Includes logical fallacies, cherry-picking, strawman arguments, appeals to authority
- **⚡ No Turn Limits**: Specify any number of turns (1-50+) for debates of any length
- **🎭 Enhanced Personalities**: Creative mode features dramatic, arrogant characters with distinct voices
- **💪 Passionate Arguments**: Debaters now sound biased, confident, and convinced they're winning

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up your API key:**
   ```bash
   cp env.example .env
   # Edit .env and add your OpenRouter API key
   ```

3. **Run via CLI:**
   ```bash
   python cli.py "Machine learning" "Traditional statistics" --mode serious --turns 8
   # Now with 4-6 sentence turns using logical fallacies and realistic debate tactics!
   ```

4. **Or start the web UI:**
   ```bash
   python app.py
   # Visit http://localhost:5000
   ```

## 📖 Features

- **🥊 Realistic Debates**: Creates lengthy, passionate debates with logical fallacies and bias
- **🔬 Synthesis Analysis**: Identifies overlaps, conflicts, and hybrid ideas  
- **💾 Smart Storage**: Saves results in organized folders
- **🖥️ Dual Interface**: Both CLI and web UI available
- **🎭 Multiple Modes**: Serious academic with fallacies or creative roleplay with personalities
- **⚡ Unlimited Turns**: No artificial limits - go from 2 to 50+ turns per side

## 🛠️ Usage

### Command Line Interface

```bash
# Basic usage - now with longer, realistic turns
python cli.py "Concept A" "Concept B"

# Specify mode and turns (no limits!)
python cli.py "Fire magic" "Ice magic" --mode creative --turns 15

# Marathon debates with logical fallacies
python cli.py "Capitalism" "Socialism" --mode serious --turns 25

# List saved duels
python cli.py --list-duels

# Show project ideas
python cli.py --project-ideas

# Test API connection
python cli.py --test-connection
```

### Web Interface

1. Start the server: `python app.py`
2. Visit `http://localhost:5000`
3. Enter your concepts and configure the debate
4. View results and explore synthesis insights

## 📁 Project Structure

```
debagent/
├── llm_client.py      # OpenRouter API integration
├── debate.py          # Debate generation engine
├── synthesis.py       # Analysis and hybrid idea generation
├── storage.py         # File storage system
├── cli.py            # Command-line interface
├── app.py            # Flask web interface
├── create_templates.py # Template generator
├── templates/        # HTML templates for web UI
├── requirements.txt  # Python dependencies
└── Vault/           # Generated debates and ideas
    ├── Duels/       # Individual debate transcripts
    └── Project_Ideas.md # Collected hybrid insights
```

## 🔧 Configuration

### Environment Variables

- `OPENROUTER_API_KEY`: Your OpenRouter API key (required)
- `FLASK_DEBUG`: Enable Flask debug mode (default: True)
- `PORT`: Web UI port (default: 5000)

### Debate Modes

**Serious Mode**: Realistic academic-style debate with logical fallacies
- Structured but passionate arguments with bias
- Uses strawman, ad hominem, cherry-picking, appeals to authority
- Intellectual arrogance and dismissiveness  
- 4-6 sentence turns with examples and evidence
- Each side convinced they're winning

**Creative Mode**: Epic roleplay-style character duel  
- Concepts embodied as arrogant, dramatic personalities
- Vivid imagery and metaphorical language
- Character-specific vocabulary and worldviews
- Boasts, insults, and power demonstrations
- 4-6 sentence turns with personality quirks

## 📊 Output Structure

Each duel generates:

1. **Debate Transcript**: Turn-by-turn arguments
2. **Synthesis Analysis**:
   - 🤝 Overlaps & Common Ground
   - ⚔️ Key Conflicts & Tensions  
   - 💡 Hybrid Ideas & Combinations
   - 📝 Summary

3. **File Storage**:
   - `Vault/Duels/YYYY-MM-DD_ConceptA_vs_ConceptB_HHMMSS.md`
   - `Vault/Project_Ideas.md` (accumulated hybrid ideas)

## 🎯 Examples

### Academic Debate
```bash
python cli.y "Quantum computing" "Classical algorithms" --mode serious --turns 4
```

### Creative Duel
```bash
python cli.py "Fire elemental magic" "Time manipulation" --mode creative --turns 3
```

### Cross-Domain Insights
```bash
python cli.py "Buddhist meditation" "Machine learning" --mode serious --turns 5
```

## 🚀 Advanced Usage

### API Integration

The project uses OpenRouter API with the `deepseek/deepseek-chat-v3.1:free` model. You can:

- Test connection: `python cli.py --test-connection`
- Adjust temperature and parameters in the code
- Switch models by modifying `llm_client.py`

### Customization

- **Debate turns**: 1-10 turns per side
- **Temperature**: Control creativity (0.0-1.0)  
- **Output directory**: Change storage location
- **Templates**: Customize web UI appearance

## 🐛 Troubleshooting

**API Connection Issues:**
- Verify your `OPENROUTER_API_KEY` in `.env`
- Check internet connectivity
- Run `python cli.py --test-connection`

**Missing Templates:**
- Run `python create_templates.py`
- Templates will be created in `templates/` directory

**Storage Errors:**
- Ensure write permissions in project directory
- Check disk space for `Vault/` folder

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with both CLI and web interfaces
5. Submit a pull request

## 📝 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ using OpenRouter API and Flask**
