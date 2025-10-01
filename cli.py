#!/usr/bin/env python3
"""
CLI Interface for Knowledge Duel Agent
Command-line tool for running concept debates
"""
import argparse
import sys
import os
from pathlib import Path

from llm_client import get_llm_client
from debate import DebateEngine, DebateConfig
from synthesis import SynthesisEngine
from storage import DuelStorage


def create_parser():
    """
    Create command-line argument parser
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Knowledge Duel Agent - Generate debates between concepts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py "Machine learning" "Traditional statistics"
  python cli.py "Fire magic" "Ice magic" --mode creative --turns 8
  python cli.py "Democracy" "Autocracy" --turns 15 --mode serious
  python cli.py "Neural networks" "Symbolic AI" --turns 10
  python cli.py --list-duels
  python cli.py --project-ideas

Note: Each turn now contains 4-6 sentences with realistic debate tactics,
logical fallacies, and passionate argumentation for more engaging debates!
        """
    )
    
    # Main arguments
    parser.add_argument(
        "concept_a",
        nargs="?",
        help="First concept to debate"
    )
    
    parser.add_argument(
        "concept_b", 
        nargs="?",
        help="Second concept to debate"
    )
    
    # Debate configuration
    parser.add_argument(
        "--mode",
        choices=["serious", "creative"],
        default="serious",
        help="Debate mode: serious (academic) or creative (roleplay)"
    )
    
    parser.add_argument(
        "--turns",
        type=int,
        default=4,
        help="Number of turns per side (default: 4, no upper limit)"
    )
    
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="LLM sampling temperature 0.0-1.0 (default: 0.7)"
    )
    
    # Storage options
    parser.add_argument(
        "--output-dir",
        default="Vault",
        help="Output directory for saved debates (default: Vault)"
    )
    
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Don't save results to files, just display"
    )
    
    parser.add_argument(
        "--no-synthesis",
        action="store_true", 
        help="Skip synthesis step, only generate debate"
    )
    
    # Info commands
    parser.add_argument(
        "--list-duels",
        action="store_true",
        help="List all saved duel files"
    )
    
    parser.add_argument(
        "--project-ideas",  
        action="store_true",
        help="Show current project ideas summary"
    )
    
    parser.add_argument(
        "--test-connection",
        action="store_true",
        help="Test LLM API connection"
    )
    
    # Verbose output
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    
    return parser


def test_connection(verbose: bool = False):
    """Test LLM API connection"""
    try:
        if verbose:
            print("Initializing LLM client...")
        
        client = get_llm_client()
        
        if verbose:
            print("Testing connection...")
        
        if client.test_connection():
            print("✓ LLM API connection successful!")
            return True
        else:
            print("✗ LLM API connection failed!")
            return False
            
    except Exception as e:
        print(f"✗ Connection error: {e}")
        return False


def list_saved_duels(output_dir: str, verbose: bool = False):
    """List all saved duel files"""
    try:
        storage = DuelStorage(output_dir)
        duels = storage.list_saved_duels()
        
        if not duels:
            print("No saved duels found.")
            return
        
        print(f"Found {len(duels)} saved duels:")
        print("-" * 60)
        
        for duel in duels:
            size_kb = duel['size'] / 1024
            print(f"{duel['date']} {duel['time']} | {duel['concepts']} ({size_kb:.1f}KB)")
            
            if verbose:
                print(f"  File: {duel['filename']}")
                print(f"  Path: {duel['path']}")
        
        print("-" * 60)
        
    except Exception as e:
        print(f"Error listing duels: {e}")


def show_project_ideas(output_dir: str):
    """Show project ideas summary"""
    try:
        storage = DuelStorage(output_dir)
        ideas_content = storage.get_project_ideas_summary()
        
        print("=" * 60)
        print("PROJECT IDEAS SUMMARY")
        print("=" * 60)
        print(ideas_content)
        
    except Exception as e:
        print(f"Error showing project ideas: {e}")


def run_duel(args):
    """Run a complete knowledge duel"""
    try:
        if args.verbose:
            print(f"Initializing Knowledge Duel Agent...")
            print(f"Concept A: {args.concept_a}")
            print(f"Concept B: {args.concept_b}")
            print(f"Mode: {args.mode}")
            print(f"Turns: {args.turns}")
        
        # Initialize components
        if args.verbose:
            print("Connecting to LLM...")
        
        llm_client = get_llm_client()
        debate_engine = DebateEngine(llm_client)
        synthesis_engine = SynthesisEngine(llm_client)
        storage = DuelStorage(args.output_dir) if not args.no_save else None
        
        # Configure debate
        config = DebateConfig(
            mode=args.mode,
            turns=args.turns,
            temperature=args.temperature
        )
        
        # Generate debate
        if args.verbose:
            print(f"Generating {args.mode} debate...")
        
        debate = debate_engine.generate_debate(
            args.concept_a,
            args.concept_b, 
            config
        )
        
        print("🥊 DEBATE TRANSCRIPT")
        print("=" * 60)
        transcript = debate_engine.format_debate_transcript(debate)
        print(transcript)
        
        # Generate synthesis if requested
        synthesis = None
        if not args.no_synthesis:
            if args.verbose:
                print("Generating synthesis...")
            
            synthesis = synthesis_engine.synthesize_debate(debate)
            
            print("\n" + "=" * 60)
            print("🔬 SYNTHESIS ANALYSIS")
            print("=" * 60)
            synthesis_report = synthesis_engine.format_synthesis_report(synthesis, debate)
            print(synthesis_report)
        
        # Save results if requested
        if not args.no_save and storage:
            if args.verbose:
                print("Saving results...")
            
            if synthesis:
                saved_path = storage.save_complete_duel(debate, synthesis)
                print(f"\n✓ Saved complete duel to: {saved_path}")
            else:
                # Save just debate (would need to implement this)
                print("\n! Synthesis skipped - results not saved")
                print("  (Complete save requires synthesis)")
        
        print(f"\n🎉 Duel complete! Generated {len(debate.turns)} turns")
        if synthesis:
            print(f"   Synthesis: {len(synthesis.hybrid_ideas)} hybrid ideas")
        
    except KeyboardInterrupt:
        print("\n⚠️  Duel interrupted by user")
    except Exception as e:
        print(f"❌ Error running duel: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()


def main():
    """Main CLI entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Handle info commands
    if args.test_connection:
        test_connection(args.verbose)
        return
    
    if args.list_duels:
        list_saved_duels(args.output_dir, args.verbose)
        return
    
    if args.project_ideas:
        show_project_ideas(args.output_dir)
        return
    
    # Validate required arguments for duel
    if not args.concept_a or not args.concept_b:
        parser.error("Both concept_a and concept_b are required for running a duel")
    
    # Validate arguments
    if args.turns < 1:
        parser.error("Number of turns must be at least 1")
    
    if args.turns > 50:
        print(f"⚠️  Warning: {args.turns} turns will generate a very long debate")
        print("   Consider using fewer turns for better readability")
    
    if args.temperature < 0.0 or args.temperature > 1.0:
        parser.error("Temperature must be between 0.0 and 1.0")
    
    # Check environment
    if not os.getenv("OPENROUTER_API_KEY"):
        print("⚠️  Warning: OPENROUTER_API_KEY not found in environment")
        print("   Create a .env file or set the environment variable")
        
        # Try to continue anyway (user might have set it differently)
        try:
            test_connection(verbose=False)
        except Exception as e:
            print(f"❌ Cannot proceed without valid API key: {e}")
            sys.exit(1)
    
    # Run the duel
    run_duel(args)


if __name__ == "__main__":
    main()
