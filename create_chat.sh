#!/bin/bash
# Helper script to quickly create chat JSON files

echo "==================================="
echo "    AI Chat Entry Creator"
echo "==================================="
echo

read -p "Title: " title
read -p "Date (YYYY-MM-DD, press Enter for today): " date
date=${date:-$(date +%Y-%m-%d)}

echo "Source:"
echo "  1) claude"
echo "  2) chatgpt"
read -p "Select (1 or 2): " source_choice

case $source_choice in
    1) source="claude" ;;
    2) source="chatgpt" ;;
    *) source="claude" ;;
esac

read -p "Tags (comma-separated): " tags_input
read -p "Summary: " summary
read -p "URL (optional): " url

# Convert comma-separated tags to JSON array
if [ -n "$tags_input" ]; then
    IFS=',' read -ra tags <<< "$tags_input"
    tags_json="["
    for i in "${!tags[@]}"; do
        tag=$(echo "${tags[$i]}" | xargs)  # trim whitespace
        if [ $i -eq 0 ]; then
            tags_json+="\"$tag\""
        else
            tags_json+=", \"$tag\""
        fi
    done
    tags_json+="]"
else
    tags_json="[]"
fi

# Create filename from title and date
clean_title=$(echo "$title" | tr ' ' '-' | tr '[:upper:]' '[:lower:]' | tr -cd '[:alnum:]-')
filename="chats/${date}-${clean_title}.json"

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

echo
echo "✓ Created: $filename"
echo
echo "Run 'python3 chat_organizer.py' to regenerate the index."
