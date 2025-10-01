#!/usr/bin/env python3
"""
Example usage demonstrations for Knowledge Duel Agent
Shows various ways to use the debate system
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from llm_client import get_llm_client
from debate import DebateEngine, DebateConfig
from synthesis import SynthesisEngine
from storage import DuelStorage


def example_serious_debate():
    """Example of running a serious academic debate"""
    print("=" * 60)
    print("EXAMPLE 1: SERIOUS ACADEMIC DEBATE")
    print("=" * 60)
    
    try:
        # Initialize components
        client = get_llm_client()
        debate_engine = DebateEngine(client)
        synthesis_engine = SynthesisEngine(client)
        storage = DuelStorage()
        
        # Configure debate
        config = DebateConfig(
            mode="serious",
            turns=3,
            temperature=0.7
        )
        
        # Generate debate
        print("🥊 Generating debate: Renewable Energy vs Nuclear Power")
        debate = debate_engine.generate_debate(
            "Renewable Energy",
            "Nuclear Power",
            config
        )
        
        # Show debate transcript
        print("\n📄 DEBATE TRANSCRIPT:")
        print("-" * 40)
        for turn in debate.turns:
            concept = debate.concept_a if turn.speaker == 'A' else debate.concept_b
            print(f"\n{turn.speaker} ({concept}):")
            print(turn.content)
        
        # Generate synthesis
        print("\n🔬 Generating synthesis...")
        synthesis = synthesis_engine.synthesize_debate(debate)
        
        print("\n💡 HYBRID IDEAS:")
        print("-" * 20)
        for i, idea in enumerate(synthesis.hybrid_ideas, 1):
            print(f"{i}. {idea}")
        
        # Save results
        saved_path = storage.save_complete_duel(debate, synthesis)
        print(f"\n💾 Saved to: {saved_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def example_creative_duel():
    """Example of running a creative roleplay duel"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: CREATIVE ROLEPLAY DUEL")
    print("=" * 60)
    
    try:
        # Initialize components
        client = get_llm_client()
        debate_engine = DebateEngine(client)
        synthesis_engine = SynthesisEngine(client)
        
        # Configure creative debate
        config = DebateConfig(
            mode="creative",
            turns=2,
            temperature=0.8  # Higher temperature for more creativity
        )
        
        # Generate creative duel
        print("🎭 Generating creative duel: Ancient Dragons vs Future AI")
        debate = debate_engine.generate_debate(
            "Ancient Dragon Wisdom",
            "Advanced AI Intelligence", 
            config
        )
        
        # Show selected turns
        print("\n🎪 CREATIVE DUEL EXCERPT:")
        print("-" * 30)
        for turn in debate.turns[:2]:  # Show first 2 turns
            concept = debate.concept_a if turn.speaker == 'A' else debate.concept_b
            print(f"\n{turn.speaker} ({concept}):")
            print(turn.content)
        
        # Quick synthesis
        synthesis = synthesis_engine.synthesize_debate(debate)
        
        print("\n🌟 MOST INTERESTING HYBRID IDEA:")
        print("-" * 35)
        if synthesis.hybrid_ideas:
            print(f"• {synthesis.hybrid_ideas[0]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def example_cross_domain():
    """Example of cross-domain concept mixing"""
    print("\n" + "=" * 60)  
    print("EXAMPLE 3: CROSS-DOMAIN CONCEPT MIXING")
    print("=" * 60)
    
    try:
        # Initialize components
        client = get_llm_client()
        debate_engine = DebateEngine(client)
        synthesis_engine = SynthesisEngine(client)
        
        # Configure debate
        config = DebateConfig(
            mode="serious",
            turns=3,
            temperature=0.7
        )
        
        # Generate cross-domain debate
        print("🔀 Generating cross-domain debate: Meditation vs Machine Learning")
        debate = debate_engine.generate_debate(
            "Buddhist Meditation Practices",
            "Machine Learning Optimization",
            config
        )
        
        # Generate synthesis  
        synthesis = synthesis_engine.synthesize_debate(debate)
        
        # Show key insights
        print("\n🧠 KEY OVERLAPS DISCOVERED:")
        print("-" * 30)
        for overlap in synthesis.overlaps:
            print(f"• {overlap}")
        
        print("\n💭 SYNTHESIS SUMMARY:")
        print("-" * 20)
        print(synthesis.summary)
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def show_storage_summary():
    """Show summary of stored results"""
    print("\n" + "=" * 60)
    print("STORAGE SUMMARY")
    print("=" * 60)
    
    try:
        storage = DuelStorage()
        
        # List saved duels
        duels = storage.list_saved_duels()
        print(f"📚 Saved duels: {len(duels)}")
        
        if duels:
            print("\nRecent duels:")
            for duel in duels[:3]:  # Show latest 3
                size_kb = duel['size'] / 1024
                print(f"  • {duel['concepts']} ({duel['date']}, {size_kb:.1f}KB)")
        
        # Show project ideas preview
        ideas_content = storage.get_project_ideas_summary()
        ideas_lines = ideas_content.split('\n')
        
        print(f"\n💡 Project Ideas file: {len(ideas_lines)} lines")
        if len(ideas_lines) > 5:
            print("Preview:")
            for line in ideas_lines[:5]:
                if line.strip():
                    print(f"  {line}")
        
    except Exception as e:
        print(f"❌ Storage error: {e}")


def main():
    """Run all examples"""
    print("🚀 Knowledge Duel Agent - Example Demonstrations")
    print("Note: These examples require a valid OpenRouter API key")
    
    # Check API key
    if not os.getenv("OPENROUTER_API_KEY"):
        print("\n⚠️  OPENROUTER_API_KEY not found!")
        print("Create a .env file with your API key to run these examples.")
        return
    
    # Test connection first
    print("\n🔍 Testing API connection...")
    try:
        client = get_llm_client()
        if client.test_connection():
            print("✓ API connection successful!")
        else:
            print("✗ API connection failed!")
            return
    except Exception as e:
        print(f"✗ Connection error: {e}")
        return
    
    # Run examples
    examples = [
        ("Serious Academic Debate", example_serious_debate),
        ("Creative Roleplay Duel", example_creative_duel), 
        ("Cross-Domain Mixing", example_cross_domain)
    ]
    
    results = []
    for name, func in examples:
        print(f"\nRunning {name}...")
        try:
            success = func()
            results.append((name, success))
        except KeyboardInterrupt:
            print(f"\n⚠️  {name} interrupted by user")
            break
        except Exception as e:
            print(f"❌ {name} failed: {e}")
            results.append((name, False))
    
    # Show storage summary
    show_storage_summary()
    
    # Final summary
    print("\n" + "=" * 60)
    print("EXAMPLES SUMMARY")
    print("=" * 60)
    
    for name, success in results:
        status = "✓" if success else "✗"
        print(f"{status} {name}")
    
    print(f"\n🎉 Examples complete! Check the Vault/ directory for saved results.")


if __name__ == "__main__":
    main()
