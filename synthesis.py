"""
Synthesis Engine for Knowledge Duel Agent
Analyzes debates and generates hybrid insights
"""
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from llm_client import get_llm_client, LLMClient
from debate import DebateResult, DebateTurn


@dataclass
class SynthesisResult:
    """
    Result of debate synthesis analysis
    
    Args:
        overlaps: Identified areas of overlap between concepts
        conflicts: Key conflicts and disagreements
        hybrid_ideas: Generated hybrid concept ideas
        summary: Overall synthesis summary
        timestamp: When analysis was performed
        metadata: Additional analysis metadata
    """
    overlaps: List[str]
    conflicts: List[str]
    hybrid_ideas: List[str]
    summary: str
    timestamp: datetime
    metadata: Optional[Dict] = None


class SynthesisEngine:
    """
    Engine for analyzing debates and generating synthesis insights
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize synthesis engine
        
        Args:
            llm_client: LLM client instance (will create default if None)
        """
        self.llm_client = llm_client or get_llm_client()
    
    def _build_synthesis_prompt(self, debate: DebateResult) -> str:
        """
        Build prompt for synthesis analysis
        
        Args:
            debate: Debate result to analyze
            
        Returns:
            Formatted synthesis prompt
        """
        # Format debate transcript for analysis
        transcript_lines = []
        for turn in debate.turns:
            concept = debate.concept_a if turn.speaker == 'A' else debate.concept_b
            transcript_lines.append(f"{turn.speaker} ({concept}): {turn.content}")
        
        transcript = "\n".join(transcript_lines)
        
        return f"""Analyze the following debate between "{debate.concept_a}" and "{debate.concept_b}":

DEBATE TRANSCRIPT:
{transcript}

Provide a structured synthesis analysis with the following sections:

## OVERLAPS
Identify 2-3 areas where both concepts share common ground, similarities, or complementary aspects. Be specific about what they share.

## CONFLICTS  
Identify 2-3 key areas of fundamental disagreement, tension, or opposition between the concepts. Explain why they conflict.

## HYBRID IDEAS
Generate 2-3 creative hybrid concepts that combine elements from both sides. These should be novel ideas that merge the strengths of both concepts in meaningful ways.

## SUMMARY
Provide a 2-3 sentence overall synthesis of the debate, highlighting the most important insights.

Format your response exactly as:

OVERLAPS:
- [Overlap 1]
- [Overlap 2] 
- [Overlap 3]

CONFLICTS:
- [Conflict 1]
- [Conflict 2]
- [Conflict 3]

HYBRID IDEAS:
- [Hybrid idea 1]
- [Hybrid idea 2]
- [Hybrid idea 3]

SUMMARY:
[Overall synthesis summary]"""
    
    def _parse_synthesis_response(self, response: str) -> Tuple[List[str], List[str], List[str], str]:
        """
        Parse LLM synthesis response into structured components
        
        Args:
            response: Raw LLM response
            
        Returns:
            Tuple of (overlaps, conflicts, hybrid_ideas, summary)
        """
        overlaps = []
        conflicts = []
        hybrid_ideas = []
        summary = ""
        
        lines = response.strip().split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check for section headers
            if line.upper().startswith('OVERLAPS:'):
                current_section = 'overlaps'
                continue
            elif line.upper().startswith('CONFLICTS:'):
                current_section = 'conflicts'
                continue
            elif line.upper().startswith('HYBRID IDEAS:'):
                current_section = 'hybrid_ideas'
                continue
            elif line.upper().startswith('SUMMARY:'):
                current_section = 'summary'
                continue
            
            # Parse content based on current section
            if current_section == 'overlaps' and line.startswith('- '):
                overlaps.append(line[2:].strip())
            elif current_section == 'conflicts' and line.startswith('- '):
                conflicts.append(line[2:].strip())
            elif current_section == 'hybrid_ideas' and line.startswith('- '):
                hybrid_ideas.append(line[2:].strip())
            elif current_section == 'summary':
                if summary:
                    summary += " " + line
                else:
                    summary = line
        
        return overlaps, conflicts, hybrid_ideas, summary.strip()
    
    def synthesize_debate(
        self, 
        debate: DebateResult,
        temperature: float = 0.7,
        max_tokens: int = 800
    ) -> SynthesisResult:
        """
        Generate synthesis analysis for a debate
        
        Args:
            debate: Debate result to synthesize
            temperature: LLM sampling temperature
            max_tokens: Maximum tokens for synthesis
            
        Returns:
            Synthesis result with insights
            
        Raises:
            Exception: If synthesis generation fails
        """
        try:
            # Generate synthesis prompt and get response
            prompt = self._build_synthesis_prompt(debate)
            
            response = self.llm_client.generate_completion(
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            # Parse response into structured components
            overlaps, conflicts, hybrid_ideas, summary = self._parse_synthesis_response(response)
            
            return SynthesisResult(
                overlaps=overlaps,
                conflicts=conflicts,
                hybrid_ideas=hybrid_ideas,
                summary=summary,
                timestamp=datetime.now(),
                metadata={
                    'debate_turns': len(debate.turns),
                    'debate_mode': debate.mode,
                    'temperature': temperature,
                    'concept_a': debate.concept_a,
                    'concept_b': debate.concept_b
                }
            )
            
        except Exception as e:
            raise Exception(f"Failed to synthesize debate: {e}")
    
    def format_synthesis_report(
        self, 
        synthesis: SynthesisResult, 
        debate: DebateResult
    ) -> str:
        """
        Format synthesis result as readable report
        
        Args:
            synthesis: Synthesis result to format
            debate: Original debate result for context
            
        Returns:
            Formatted synthesis report
        """
        lines = [
            f"# Synthesis: {debate.concept_a} ⚡ {debate.concept_b}",
            "",
            f"**Generated:** {synthesis.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Debate Mode:** {debate.mode.title()}",
            f"**Analysis of:** {len(debate.turns)} debate turns",
            "",
            "## 🤝 Overlaps & Common Ground",
            ""
        ]
        
        for overlap in synthesis.overlaps:
            lines.append(f"- {overlap}")
        
        lines.extend([
            "",
            "## ⚔️ Key Conflicts & Tensions",
            ""
        ])
        
        for conflict in synthesis.conflicts:
            lines.append(f"- {conflict}")
        
        lines.extend([
            "",
            "## 💡 Hybrid Ideas & Combinations",
            ""
        ])
        
        for idea in synthesis.hybrid_ideas:
            lines.append(f"- {idea}")
        
        lines.extend([
            "",
            "## 📝 Summary",
            "",
            synthesis.summary,
            "",
            "---",
            "*Generated by Knowledge Duel Agent*"
        ])
        
        return "\n".join(lines)
    
    def extract_project_ideas(self, synthesis: SynthesisResult) -> List[str]:
        """
        Extract potential project ideas from synthesis hybrid ideas
        
        Args:
            synthesis: Synthesis result to extract from
            
        Returns:
            List of formatted project idea strings
        """
        project_ideas = []
        
        for i, hybrid_idea in enumerate(synthesis.hybrid_ideas, 1):
            # Format as project idea with timestamp
            project_idea = f"**Hybrid Concept {i}:** {hybrid_idea} *(from synthesis {synthesis.timestamp.strftime('%Y-%m-%d')})*"
            project_ideas.append(project_idea)
        
        return project_ideas


if __name__ == "__main__":
    # Test the synthesis engine
    from debate import DebateEngine, DebateConfig
    
    print("Testing synthesis engine...")
    
    # Generate a test debate first
    debate_engine = DebateEngine()
    synthesis_engine = SynthesisEngine()
    
    try:
        # Create test debate
        config = DebateConfig(mode="serious", turns=3)
        debate = debate_engine.generate_debate(
            "Machine learning",
            "Traditional statistics",
            config
        )
        
        print(f"Generated debate with {len(debate.turns)} turns")
        
        # Generate synthesis
        synthesis = synthesis_engine.synthesize_debate(debate)
        
        print(f"\nSynthesis results:")
        print(f"- {len(synthesis.overlaps)} overlaps")
        print(f"- {len(synthesis.conflicts)} conflicts") 
        print(f"- {len(synthesis.hybrid_ideas)} hybrid ideas")
        
        # Show formatted report
        print("\n" + "="*60)
        print("SYNTHESIS REPORT:")
        print("="*60)
        print(synthesis_engine.format_synthesis_report(synthesis, debate))
        
        # Show project ideas
        project_ideas = synthesis_engine.extract_project_ideas(synthesis)
        print("\n" + "="*40)
        print("PROJECT IDEAS:")
        print("="*40)
        for idea in project_ideas:
            print(f"- {idea}")
        
    except Exception as e:
        print(f"Error: {e}")
