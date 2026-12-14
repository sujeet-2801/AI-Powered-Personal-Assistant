#!/usr/bin/env python
"""Demo script to test Jarvis commands without requiring voice input."""

from main import JarvisApp


def simulate_command(app: JarvisApp, command: str) -> str:
    """Simulate a user command."""
    print(f"\nYou: {command}")
    result = app.handle_command(command)
    print(f"JARVIS: {result}")
    return result


def main():
    """Run demo with sample commands."""
    app = JarvisApp()
    
    print("=" * 60)
    print("JARVIS - Interactive Command Demo")
    print("=" * 60)
    
    # Test commands
    test_commands = [
        "hello",
        "set my name as Alex",
        "hello",  # Should use the new name
        "who are you",
        "open whatsapp",
        "open chrome",
        "search python programming",
        "what time is it",
        "what's the date",
        "remember birthday as 15 july",
        "what do you remember",
        "open photoshop",  # Unknown app
        "open notepad",
        "toggle voice",
        "thanks",
        "exit",
    ]
    
    for cmd in test_commands:
        result = simulate_command(app, cmd)
        if result == "EXIT":
            break
    
    print("\n" + "=" * 60)
    print("Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
