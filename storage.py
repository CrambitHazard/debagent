"""
File Storage System for Knowledge Duel Agent
Handles saving debates and synthesis results to organized folders
"""
import os
import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from dataclasses import asdict

from debate import DebateResult
from synthesis import SynthesisResult


class DuelStorage:
    """
    Simple file-based storage system for debate results
    
    Directory structure:
    Vault/
    ├── Duels/
    │   ├── YYYY-MM-DD_ConceptA_vs_ConceptB_HHMMSS.md
    │   └── ...
    ├── Project_Ideas.md
    └── metadata/
        ├── debate_TIMESTAMP.json
        └── synthesis_TIMESTAMP.json
    """
    
    def __init__(self, base_dir: str = "Vault"):
        """
        Initialize storage system
        
        Args:
            base_dir: Base directory for all storage (default: "Vault")
        """
        self.base_dir = Path(base_dir)
        self.duels_dir = self.base_dir / "Duels"
        self.metadata_dir = self.base_dir / "metadata"
        self.project_ideas_file = self.base_dir / "Project_Ideas.md"
        
        # Create directories if they don't exist
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist"""
        self.base_dir.mkdir(exist_ok=True)
        self.duels_dir.mkdir(exist_ok=True)
        self.metadata_dir.mkdir(exist_ok=True)
        
        # Create Project_Ideas.md if it doesn't exist
        if not self.project_ideas_file.exists():
            with open(self.project_ideas_file, 'w', encoding='utf-8') as f:
                f.write("# Project Ideas from Knowledge Duels\n\n")
                f.write("*Generated hybrid concepts and insights*\n\n")
                f.write("---\n\n")
    
    def _sanitize_filename(self, text: str) -> str:
        """
        Sanitize text for use in filenames
        
        Args:
            text: Text to sanitize
            
        Returns:
            Sanitized filename-safe text
        """
        # Replace spaces and special characters
        sanitized = text.replace(" ", "_")
        sanitized = "".join(c for c in sanitized if c.isalnum() or c in "_-")
        return sanitized[:50]  # Limit length
    
    def save_complete_duel(
        self, 
        debate: DebateResult, 
        synthesis: SynthesisResult,
        include_metadata: bool = True
    ) -> str:
        """
        Save complete duel (debate + synthesis) to files
        
        Args:
            debate: Debate result to save
            synthesis: Synthesis result to save
            include_metadata: Whether to save metadata JSON files
            
        Returns:
            Path to saved main transcript file
        """
        # Generate filename
        timestamp_str = debate.timestamp.strftime("%Y-%m-%d_%H%M%S")
        concept_a_clean = self._sanitize_filename(debate.concept_a)
        concept_b_clean = self._sanitize_filename(debate.concept_b)
        
        filename = f"{timestamp_str}_{concept_a_clean}_vs_{concept_b_clean}.md"
        filepath = self.duels_dir / filename
        
        # Create complete transcript
        transcript = self._create_complete_transcript(debate, synthesis)
        
        # Save main transcript
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(transcript)
        
        # Save metadata if requested
        if include_metadata:
            self._save_metadata_files(debate, synthesis, timestamp_str)
        
        # Update project ideas
        self._append_to_project_ideas(synthesis, debate)
        
        return str(filepath)
    
    def _create_complete_transcript(
        self, 
        debate: DebateResult, 
        synthesis: SynthesisResult
    ) -> str:
        """
        Create complete transcript combining debate and synthesis
        
        Args:
            debate: Debate result
            synthesis: Synthesis result
            
        Returns:
            Complete transcript as markdown string
        """
        lines = [
            f"# Knowledge Duel: {debate.concept_a} vs {debate.concept_b}",
            "",
            f"**Generated:** {debate.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Mode:** {debate.mode.title()}",
            f"**Turns:** {len(debate.turns)}",
            "",
            "## Debate Transcript",
            ""
        ]
        
        # Add debate turns
        for turn in debate.turns:
            concept = debate.concept_a if turn.speaker == 'A' else debate.concept_b
            lines.extend([
                f"**{turn.speaker} ({concept}):**",
                turn.content,
                ""
            ])
        
        # Add synthesis section
        lines.extend([
            "---",
            "",
            "## Synthesis Analysis",
            "",
            "### 🤝 Overlaps & Common Ground",
            ""
        ])
        
        for overlap in synthesis.overlaps:
            lines.append(f"- {overlap}")
        
        lines.extend([
            "",
            "### ⚔️ Key Conflicts & Tensions",
            ""
        ])
        
        for conflict in synthesis.conflicts:
            lines.append(f"- {conflict}")
        
        lines.extend([
            "",
            "### 💡 Hybrid Ideas & Combinations",
            ""
        ])
        
        for idea in synthesis.hybrid_ideas:
            lines.append(f"- {idea}")
        
        lines.extend([
            "",
            "### 📝 Summary",
            "",
            synthesis.summary,
            "",
            "---",
            "",
            f"*Generated by Knowledge Duel Agent on {synthesis.timestamp.strftime('%Y-%m-%d at %H:%M:%S')}*"
        ])
        
        return "\n".join(lines)
    
    def _save_metadata_files(
        self, 
        debate: DebateResult, 
        synthesis: SynthesisResult,
        timestamp_str: str
    ):
        """
        Save metadata JSON files for analysis/indexing
        
        Args:
            debate: Debate result
            synthesis: Synthesis result  
            timestamp_str: Timestamp string for filenames
        """
        # Save debate metadata
        debate_metadata = {
            'concept_a': debate.concept_a,
            'concept_b': debate.concept_b,
            'mode': debate.mode,
            'turns': [asdict(turn) for turn in debate.turns],
            'timestamp': debate.timestamp.isoformat(),
            'metadata': debate.metadata
        }
        
        debate_file = self.metadata_dir / f"debate_{timestamp_str}.json"
        with open(debate_file, 'w', encoding='utf-8') as f:
            json.dump(debate_metadata, f, indent=2, ensure_ascii=False)
        
        # Save synthesis metadata
        synthesis_metadata = {
            'overlaps': synthesis.overlaps,
            'conflicts': synthesis.conflicts,
            'hybrid_ideas': synthesis.hybrid_ideas,
            'summary': synthesis.summary,
            'timestamp': synthesis.timestamp.isoformat(),
            'metadata': synthesis.metadata
        }
        
        synthesis_file = self.metadata_dir / f"synthesis_{timestamp_str}.json"
        with open(synthesis_file, 'w', encoding='utf-8') as f:
            json.dump(synthesis_metadata, f, indent=2, ensure_ascii=False)
    
    def _append_to_project_ideas(self, synthesis: SynthesisResult, debate: DebateResult):
        """
        Append hybrid ideas to Project_Ideas.md file
        
        Args:
            synthesis: Synthesis result with hybrid ideas
            debate: Original debate for context
        """
        if not synthesis.hybrid_ideas:
            return
        
        # Read existing content
        existing_content = ""
        if self.project_ideas_file.exists():
            with open(self.project_ideas_file, 'r', encoding='utf-8') as f:
                existing_content = f.read().strip()
        
        # Prepare new content
        new_lines = [
            "",
            f"## From {debate.concept_a} ⚡ {debate.concept_b}",
            f"*Generated: {synthesis.timestamp.strftime('%Y-%m-%d %H:%M:%S')}*",
            ""
        ]
        
        for i, idea in enumerate(synthesis.hybrid_ideas, 1):
            new_lines.append(f"{i}. **{idea}**")
        
        new_lines.extend(["", "---", ""])
        
        # Append to file
        with open(self.project_ideas_file, 'w', encoding='utf-8') as f:
            f.write(existing_content)
            f.write("\n".join(new_lines))
    
    def list_saved_duels(self) -> List[dict]:
        """
        List all saved duel files with metadata
        
        Returns:
            List of duel file information dictionaries
        """
        duels = []
        
        if not self.duels_dir.exists():
            return duels
        
        for file_path in self.duels_dir.glob("*.md"):
            # Parse filename for basic info
            filename = file_path.stem
            parts = filename.split("_")
            
            if len(parts) >= 4:
                date_str = parts[0]
                time_str = parts[1] 
                concept_info = "_".join(parts[2:])
                
                duels.append({
                    'filename': file_path.name,
                    'path': str(file_path),
                    'date': date_str,
                    'time': time_str,
                    'concepts': concept_info.replace("_vs_", " vs "),
                    'size': file_path.stat().st_size
                })
        
        # Sort by filename (which includes timestamp)
        duels.sort(key=lambda x: x['filename'], reverse=True)
        return duels
    
    def get_project_ideas_summary(self) -> str:
        """
        Get summary of current project ideas
        
        Returns:
            Content of Project_Ideas.md file
        """
        if not self.project_ideas_file.exists():
            return "No project ideas generated yet."
        
        with open(self.project_ideas_file, 'r', encoding='utf-8') as f:
            return f.read()


if __name__ == "__main__":
    # Test the storage system
    from debate import DebateEngine, DebateConfig
    from synthesis import SynthesisEngine
    
    print("Testing storage system...")
    
    # Initialize components
    storage = DuelStorage()
    debate_engine = DebateEngine()
    synthesis_engine = SynthesisEngine()
    
    try:
        # Generate test duel
        config = DebateConfig(mode="creative", turns=2)
        debate = debate_engine.generate_debate(
            "Fire magic",
            "Water elementals",
            config
        )
        
        synthesis = synthesis_engine.synthesize_debate(debate)
        
        # Save complete duel
        saved_path = storage.save_complete_duel(debate, synthesis)
        print(f"✓ Saved duel to: {saved_path}")
        
        # List saved duels
        duels = storage.list_saved_duels()
        print(f"✓ Found {len(duels)} saved duels")
        
        if duels:
            latest = duels[0]
            print(f"  Latest: {latest['concepts']} ({latest['date']})")
        
        # Show project ideas
        ideas_content = storage.get_project_ideas_summary()
        print(f"✓ Project ideas file has {len(ideas_content)} characters")
        print(f"  Preview: {ideas_content[:200]}...")
        
    except Exception as e:
        print(f"Error: {e}")
