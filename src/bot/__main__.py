import sys
import asyncio
from src.bot.review import review_matches

async def main():
    if len(sys.argv) < 2:
        print("Usage: python -m bot [command]")
        print("Available commands: review-matches")
        sys.exit(1)

    command = sys.argv[1]

    if command == 'review-matches':
        await review_matches()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
