# AI Chat Organizer

A Python tool to organize your Claude and ChatGPT conversations by date and tags, creating an accessible, searchable HTML directory.

## Features

- 📅 **Organize by Date**: Automatically groups chats by month and year
- 🏷️ **Tag-based Organization**: Filter and browse by custom tags
- 🔍 **Search Functionality**: Full-text search across titles, tags, and summaries
- 🎨 **Beautiful UI**: Clean, responsive interface with real-time filtering
- 🔗 **Quick Access**: Direct links to original chat files and URLs
- 📊 **Statistics**: View chat counts by source, date, and tags
- 🤖 **Multi-Source**: Supports both Claude and ChatGPT exports

## Installation

### Requirements

- Python 3.7 or higher
- No external dependencies required (uses only Python standard library)

### Setup

1. Clone or download this repository
2. Make the script executable (optional):
   ```bash
   chmod +x chat_organizer.py
   ```

## Usage

### Quick Start

1. **Create a chats directory** (if it doesn't exist):
   ```bash
   mkdir chats
   ```

2. **Add your chat JSON files** to the `chats/` directory

3. **Run the organizer**:
   ```bash
   python3 chat_organizer.py
   ```

4. **Open the generated index**:
   - Open `organized_chats/index.html` in your browser
   - Or use the file path printed in the terminal

### Command Line Options

```bash
python3 chat_organizer.py [OPTIONS]

Options:
  --chats-dir DIR     Directory containing chat JSON files (default: chats)
  --output-dir DIR    Output directory for organized chats (default: organized_chats)
  -h, --help          Show help message
```

### Examples

Organize chats from a custom directory:
```bash
python3 chat_organizer.py --chats-dir ~/my-ai-chats --output-dir ~/organized
```

## Chat JSON Format

The organizer supports a simple JSON format for chat metadata. Create one JSON file per chat:

### Recommended Format

```json
{
  "title": "Your Chat Title",
  "date": "2026-01-18",
  "source": "claude",
  "tags": ["python", "web-development", "tutorial"],
  "summary": "A brief description of what was discussed in this chat",
  "url": "https://claude.ai/chat/your-chat-id"
}
```

### Field Descriptions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | Yes | The chat title or topic |
| `date` | string | Yes | Date in YYYY-MM-DD format |
| `source` | string | Yes | Either "claude" or "chatgpt" |
| `tags` | array | No | List of tag strings for categorization |
| `summary` | string | No | Brief description of the chat content |
| `url` | string | No | Direct link to the original chat |

### Supported Date Formats

The organizer accepts various date formats:
- `2026-01-18`
- `2026-01-18 14:30:00`
- `2026-01-18T14:30:00`
- `2026-01-18T14:30:00.000Z`

## How to Export Your Chats

### From Claude (claude.ai)

Claude doesn't have a built-in export feature yet, so you'll need to manually create JSON files:

1. Open a chat conversation
2. Copy the chat URL from your browser
3. Create a JSON file with the chat metadata:
   ```json
   {
     "title": "Topic from chat",
     "date": "2026-01-18",
     "source": "claude",
     "tags": ["relevant", "tags"],
     "summary": "What you discussed",
     "url": "https://claude.ai/chat/abc123"
   }
   ```
4. Save as `chats/descriptive-name.json`

**Tip**: Name your files descriptively, e.g., `2026-01-15-python-web-scraping.json`

### From ChatGPT (chat.openai.com)

#### Method 1: Manual JSON Creation (Recommended)

Similar to Claude, create JSON files manually:

1. Open the chat you want to save
2. Copy the chat URL
3. Create a JSON file with metadata
4. Save in the `chats/` directory

#### Method 2: ChatGPT Export (for reference)

ChatGPT has an export feature, but the format may need conversion:

1. Go to ChatGPT Settings → Data Controls
2. Click "Export data"
3. Wait for the email with your data
4. Extract the conversations from the ZIP file
5. Use the provided format or convert to the recommended format

**Note**: ChatGPT exports include full conversation content. You may want to extract just the metadata for this organizer.

### Batch Creation Script

For creating multiple chat JSONs quickly, you can use this template:

```bash
#!/bin/bash
# create_chat.sh - Helper script to create chat JSON files

read -p "Title: " title
read -p "Date (YYYY-MM-DD): " date
read -p "Source (claude/chatgpt): " source
read -p "Tags (comma-separated): " tags_input
read -p "Summary: " summary
read -p "URL: " url

# Convert comma-separated tags to JSON array
IFS=',' read -ra tags <<< "$tags_input"
tags_json=$(printf ',"%s"' "${tags[@]}")
tags_json="[${tags_json:1}]"

# Create filename from title and date
filename="chats/${date}-$(echo $title | tr ' ' '-' | tr '[:upper:]' '[:lower:]').json"

# Generate JSON
cat > "$filename" <<EOF
{
  "title": "$title",
  "date": "$date",
  "source": "$source",
  "tags": $tags_json,
  "summary": "$summary",
  "url": "$url"
}
EOF

echo "Created: $filename"
```

Make it executable: `chmod +x create_chat.sh`

## Using the HTML Directory

### Main Features

1. **Search Bar**: Type to search across all chat titles, tags, and summaries
2. **Source Filter**: Click "All", "Claude", or "ChatGPT" to filter by source
3. **Tag Cloud**: Click tags to filter chats (click again to deselect)
4. **View Toggle**: Switch between "By Date" (chronological) and "By Tags" (topical) views
5. **Statistics**: See total chats, tags, and currently visible chats

### Tips

- **Multiple Tags**: Click multiple tags to find chats with any of those tags
- **Combined Filters**: Use search + source filter + tags together
- **Date View**: Best for recent chat review or timeline browsing
- **Tag View**: Best for topical research or finding related discussions
- **Links**: Each chat card has links to the JSON file and original chat URL (if provided)

## Examples

Check the `chats/` directory for example files:

- `example_claude_chat.json` - Claude chat about Python web scraping
- `example_chatgpt_chat.json` - ChatGPT chat about React state management
- `example_coding_help.json` - Debugging session
- `example_algorithm_discussion.json` - Algorithm learning
- `example_database_design.json` - Database design consultation

## Project Structure

```
project-euler-sandbox/
├── chat_organizer.py           # Main Python script
├── CHAT_ORGANIZER_README.md    # This file
├── chats/                      # Your chat JSON files
│   ├── example_*.json          # Example chat files
│   └── your-chats.json         # Add your chats here
└── organized_chats/            # Generated output
    └── index.html              # Your organized chat directory
```

## Customization

### Styling

The HTML output includes embedded CSS. To customize:

1. Run the organizer once to generate the HTML
2. Edit the `<style>` section in `organized_chats/index.html`
3. Or modify the `_generate_html_content()` method in `chat_organizer.py`

### Extending the Script

The `ChatOrganizer` class can be extended:

```python
from chat_organizer import ChatOrganizer

# Custom organizer
organizer = ChatOrganizer('my_chats', 'output')
organizer.load_chats()

# Access organized data
by_date = organizer.organize_by_date()
by_tags = organizer.organize_by_tags()

# Custom processing
for tag, chats in by_tags.items():
    print(f"Tag {tag}: {len(chats)} chats")
```

## Troubleshooting

### "No JSON files found"

- Make sure your chat files are in the `chats/` directory
- Check that files have `.json` extension
- Verify you're running the command from the correct directory

### "Error loading [file]"

- Validate your JSON syntax using a JSON validator
- Check that all required fields (`title`, `date`, `source`) are present
- Ensure date format is valid (YYYY-MM-DD)

### HTML doesn't display correctly

- Try opening in a different browser
- Check browser console for JavaScript errors
- Verify the HTML file was fully generated

### Tags not showing

- Make sure tags are an array: `["tag1", "tag2"]`
- Not a string: `"tag1, tag2"` (incorrect)
- Check for typos in JSON syntax

## Best Practices

1. **Consistent Tagging**: Use a consistent set of tags across chats
2. **Descriptive Titles**: Make titles searchable and meaningful
3. **Regular Organization**: Run the organizer regularly to keep your directory updated
4. **Backup**: Keep your `chats/` directory backed up
5. **Naming Convention**: Use descriptive filenames like `YYYY-MM-DD-topic.json`

## Tips for Effective Tagging

Good tag categories:

- **Technology**: python, javascript, react, nodejs, sql
- **Type**: tutorial, debugging, help, learning, project
- **Domain**: web-development, data-science, algorithms, design
- **Complexity**: beginner, intermediate, advanced
- **Status**: completed, ongoing, reference, follow-up

## Future Enhancements

Potential features to add:

- [ ] Markdown export option
- [ ] Full-text search in chat content (not just metadata)
- [ ] Chat content preview in cards
- [ ] Export filtered results
- [ ] Integration with Claude/ChatGPT APIs
- [ ] Automatic tagging using AI
- [ ] Date range filtering
- [ ] Favorite/bookmark system

## Contributing

Feel free to extend this tool for your needs! Some ideas:

- Add support for other AI chat platforms
- Implement automatic chat content extraction
- Create browser extensions for easier export
- Add collaborative features for team chat organization

## License

This is a utility script - use freely for personal or commercial purposes.

## Questions?

If you run into issues or have questions about using the chat organizer, feel free to reach out or open an issue.

---

**Happy Organizing! 🎉**

Keep all your AI conversations neatly organized and easily accessible.
