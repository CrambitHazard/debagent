"""
Debate Engine for Knowledge Duel Agent
Generates structured debate transcripts between two concepts
"""
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import re

from llm_client import get_llm_client, LLMClient


@dataclass
class DebateConfig:
    """
    Configuration for debate generation
    
    Args:
        mode: 'serious' for academic debate, 'creative' for roleplay
        turns: Number of turns per side (default: 4, no upper limit)
        max_tokens_per_turn: Maximum tokens per debate turn (increased for longer turns)
        temperature: LLM sampling temperature
    """
    mode: str = "serious"
    turns: int = 4
    max_tokens_per_turn: int = 800  # Increased for longer, more detailed turns
    temperature: float = 0.7


@dataclass
class DebateTurn:
    """
    Single turn in a debate
    
    Args:
        speaker: 'A' or 'B'
        content: The actual argument/statement
        turn_number: Turn number in sequence
    """
    speaker: str
    content: str
    turn_number: int


@dataclass
class DebateResult:
    """
    Complete debate result
    
    Args:
        concept_a: First concept being debated
        concept_b: Second concept being debated
        mode: Debate mode used
        turns: List of debate turns
        timestamp: When debate was generated
        metadata: Additional metadata
    """
    concept_a: str
    concept_b: str
    mode: str
    turns: List[DebateTurn]
    timestamp: datetime
    metadata: Optional[Dict] = None


class DebateEngine:
    """
    Engine for generating structured debates between concepts
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize debate engine
        
        Args:
            llm_client: LLM client instance (will create default if None)
        """
        self.llm_client = llm_client or get_llm_client()
    
    def _build_prompt(
        self, 
        concept_a: str, 
        concept_b: str, 
        config: DebateConfig
    ) -> str:
        """
        Build the initial prompt for debate generation
        
        Args:
            concept_a: First concept
            concept_b: Second concept  
            config: Debate configuration
            
        Returns:
            Formatted prompt string
        """
        if config.mode == "serious":
            return f"""You are simulating a REALISTIC, heated academic debate between two passionate advocates. Make this feel like a real debate with actual argumentation tactics.

Entity A represents and argues for: {concept_a}
Entity B represents and argues for: {concept_b}

CRITICAL INSTRUCTIONS for realistic debate:
- Generate exactly {config.turns} turns per side ({config.turns * 2} total turns)
- Alternate between speakers (start with A)
- Each turn MUST be AT LEAST 3-4 sentences, preferably longer (4-6 sentences)
- Each debater should use realistic argumentation tactics including:
  * Logical fallacies (strawman, ad hominem, false dichotomy, appeal to authority, etc.)
  * Cherry-picking favorable evidence
  * Misrepresenting opponent's position slightly
  * Using emotional appeals mixed with logic
  * Attacking weaknesses in opponent's previous argument
  * Bringing up new evidence or examples to support their side
- Make arguments substantive but also passionate and a bit biased
- Each side should feel like they're "winning" from their perspective
- Include specific examples, statistics, or scenarios when possible
- Show intellectual arrogance and dismissiveness toward the opponent
- Use rhetorical questions and confident assertions

DEBATE TACTICS TO INCLUDE:
- Strawman: Misrepresent opponent's argument to make it easier to attack
- Cherry-picking: Select only favorable evidence while ignoring contradictory data
- Appeal to authority: "Leading experts agree that..."
- False dichotomy: "You're either with X or against progress"
- Ad hominem: Subtle personal attacks on competence or bias
- Moving goalposts: Shift criteria when losing ground
- Whataboutism: "But what about..." to deflect criticism

Label each turn clearly as "A:" or "B:"

Format your response exactly like this:
A: [Entity A's substantial opening argument with bias and fallacies - 4-6 sentences]

B: [Entity B's aggressive counter-argument attacking A's position - 4-6 sentences]

A: [Entity A's response with new evidence and attacking B's credibility - 4-6 sentences]

B: [Entity B's escalated response with emotional appeals and strawman - 4-6 sentences]

[Continue alternating until {config.turns} turns each]

Make this feel like a REAL debate where both sides are convinced they're right and the other is wrong. Begin the debate now:"""

        else:  # creative mode
            return f"""You are simulating an epic creative duel between two embodied concepts who are natural rivals. Make this dramatic and engaging!

Entity A embodies: {concept_a}
Entity B embodies: {concept_b}

INSTRUCTIONS for epic creative duel:
- Generate exactly {config.turns} turns per side ({config.turns * 2} total turns)
- Alternate between speakers (start with A)
- Each turn MUST be AT LEAST 3-4 sentences, preferably longer (4-6 sentences)
- Entity A speaks AS IF they ARE {concept_a} personified with full personality
- Entity B speaks AS IF they ARE {concept_b} personified with full personality
- Include their powers, abilities, philosophies, and worldviews
- Make them arrogant about their strengths and dismissive of their opponent
- Use dramatic language, metaphors, and vivid imagery
- Include specific examples of their capabilities or influence
- Show personality quirks and speaking styles unique to each concept
- Make insults and boasts feel natural to their character
- Reference their domain of expertise or influence in the world

CHARACTER DEVELOPMENT:
- Give each concept a distinct voice and personality
- Show their pride in their abilities and domain
- Include their relationship with humans/world
- Make them competitive and somewhat condescending
- Use vocabulary and references appropriate to their nature

Label each turn clearly as "A:" or "B:"

Format your response exactly like this:
A: [Entity A speaking as {concept_a} with personality and powers - 4-6 sentences]

B: [Entity B speaking as {concept_b} with attitude and abilities - 4-6 sentences]

A: [Entity A's response in character with boasts and dismissals - 4-6 sentences]

B: [Entity B's character response with insults and demonstrations - 4-6 sentences]

[Continue alternating until {config.turns} turns each]

Make this an EPIC battle of personalities and worldviews. Begin the creative duel now:"""
    
    def _parse_debate_response(self, response: str) -> List[DebateTurn]:
        """
        Parse LLM response into structured debate turns
        
        Args:
            response: Raw LLM response text
            
        Returns:
            List of parsed debate turns
        """
        turns = []
        lines = response.strip().split('\n')
        
        current_speaker = None
        current_content = []
        turn_number = 1
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if line starts with speaker label
            speaker_match = re.match(r'^([AB]):\s*(.+)', line)
            if speaker_match:
                # Save previous turn if exists
                if current_speaker and current_content:
                    turns.append(DebateTurn(
                        speaker=current_speaker,
                        content=' '.join(current_content).strip(),
                        turn_number=turn_number
                    ))
                    turn_number += 1
                
                # Start new turn
                current_speaker = speaker_match.group(1)
                current_content = [speaker_match.group(2)]
            else:
                # Continue current turn content
                if current_speaker:
                    current_content.append(line)
        
        # Add final turn
        if current_speaker and current_content:
            turns.append(DebateTurn(
                speaker=current_speaker,
                content=' '.join(current_content).strip(),
                turn_number=turn_number
            ))
        
        return turns
    
    def generate_debate(
        self,
        concept_a: str,
        concept_b: str,
        config: Optional[DebateConfig] = None
    ) -> DebateResult:
        """
        Generate a complete debate between two concepts
        
        Args:
            concept_a: First concept to debate
            concept_b: Second concept to debate
            config: Debate configuration (uses defaults if None)
            
        Returns:
            Complete debate result
            
        Raises:
            Exception: If debate generation fails
        """
        if not config:
            config = DebateConfig()
        
        # Build and send prompt
        prompt = self._build_prompt(concept_a, concept_b, config)
        
        try:
            response = self.llm_client.generate_completion(
                prompt=prompt,
                max_tokens=config.max_tokens_per_turn * config.turns * 2 + 100,
                temperature=config.temperature
            )
            
            # Parse response into turns
            turns = self._parse_debate_response(response)
            
            # Validate we got expected number of turns
            if len(turns) < config.turns:
                print(f"Warning: Expected {config.turns * 2} turns, got {len(turns)}")
            
            return DebateResult(
                concept_a=concept_a,
                concept_b=concept_b,
                mode=config.mode,
                turns=turns,
                timestamp=datetime.now(),
                metadata={
                    'expected_turns': config.turns * 2,
                    'actual_turns': len(turns),
                    'temperature': config.temperature
                }
            )
            
        except Exception as e:
            raise Exception(f"Failed to generate debate: {e}")
    
    def format_debate_transcript(self, debate: DebateResult) -> str:
        """
        Format debate result as readable transcript
        
        Args:
            debate: Debate result to format
            
        Returns:
            Formatted transcript string
        """
        lines = [
            f"# Knowledge Duel: {debate.concept_a} vs {debate.concept_b}",
            "",
            f"**Mode:** {debate.mode.title()}",
            f"**Generated:** {debate.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Turns:** {len(debate.turns)}",
            "",
            "## Debate Transcript",
            ""
        ]
        
        for turn in debate.turns:
            concept = debate.concept_a if turn.speaker == 'A' else debate.concept_b
            lines.extend([
                f"**{turn.speaker} ({concept}):**",
                turn.content,
                ""
            ])
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Test the debate engine
    engine = DebateEngine()
    
    # Test serious mode
    print("Testing serious mode debate...")
    serious_config = DebateConfig(mode="serious", turns=3)
    
    try:
        debate = engine.generate_debate(
            "Quantum computing",
            "Classical algorithms",
            serious_config
        )
        
        print(f"Generated {len(debate.turns)} turns")
        print("\nTranscript:")
        print(engine.format_debate_transcript(debate))
        
    except Exception as e:
        print(f"Error: {e}")
    
    # Test creative mode  
    print("\n" + "="*50)
    print("Testing creative mode debate...")
    creative_config = DebateConfig(mode="creative", turns=2)
    
    try:
        debate = engine.generate_debate(
            "Fire elemental magic",
            "Ice wizard powers",
            creative_config
        )
        
        print(f"Generated {len(debate.turns)} turns")
        print("\nTranscript:")
        print(engine.format_debate_transcript(debate))
        
    except Exception as e:
        print(f"Error: {e}")
