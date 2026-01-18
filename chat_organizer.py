#!/usr/bin/env python3
"""
AI Chat Organizer
Organizes Claude and ChatGPT chats by date and tags into an accessible directory.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set
from collections import defaultdict


class ChatOrganizer:
    """Organizes AI chats from Claude and ChatGPT into a searchable directory."""

    def __init__(self, chats_dir: str = "chats", output_dir: str = "organized_chats"):
        """
        Initialize the chat organizer.

        Args:
            chats_dir: Directory containing chat JSON files
            output_dir: Directory for organized output
        """
        self.chats_dir = Path(chats_dir)
        self.output_dir = Path(output_dir)
        self.chats: List[Dict] = []
        self.all_tags: Set[str] = set()

    def load_chats(self):
        """Load all chat files from the chats directory."""
        if not self.chats_dir.exists():
            print(f"Error: Directory '{self.chats_dir}' not found.")
            print("Please create it and add your chat JSON files.")
            return

        json_files = list(self.chats_dir.glob("*.json"))

        if not json_files:
            print(f"No JSON files found in '{self.chats_dir}'")
            return

        print(f"Loading {len(json_files)} chat files...")

        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    chat_data = json.load(f)

                # Normalize the chat data structure
                normalized = self._normalize_chat(chat_data, file_path)
                self.chats.append(normalized)

                # Collect all unique tags
                if normalized['tags']:
                    self.all_tags.update(normalized['tags'])

            except Exception as e:
                print(f"Error loading {file_path}: {e}")

        print(f"Loaded {len(self.chats)} chats successfully.")

    def _normalize_chat(self, chat_data: Dict, file_path: Path) -> Dict:
        """
        Normalize chat data to a standard format.

        Supports:
        - Custom format with metadata
        - Claude export format
        - ChatGPT export format
        """
        normalized = {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'title': '',
            'date': datetime.now(),
            'source': 'unknown',
            'tags': [],
            'summary': '',
            'url': ''
        }

        # Custom format (recommended)
        if 'title' in chat_data:
            normalized['title'] = chat_data['title']
            normalized['date'] = self._parse_date(chat_data.get('date', ''))
            normalized['source'] = chat_data.get('source', 'unknown')
            normalized['tags'] = chat_data.get('tags', [])
            normalized['summary'] = chat_data.get('summary', '')
            normalized['url'] = chat_data.get('url', '')

        # ChatGPT export format
        elif 'create_time' in chat_data:
            normalized['title'] = chat_data.get('title', 'Untitled Chat')
            normalized['date'] = datetime.fromtimestamp(chat_data['create_time'])
            normalized['source'] = 'chatgpt'
            # Try to extract tags from title or content
            normalized['tags'] = self._extract_tags_from_content(chat_data)
            normalized['url'] = ''

        # Claude export format (adjust based on actual format)
        elif 'name' in chat_data or 'conversation' in chat_data:
            normalized['title'] = chat_data.get('name', 'Untitled Chat')
            normalized['date'] = self._parse_date(chat_data.get('created_at', ''))
            normalized['source'] = 'claude'
            normalized['tags'] = chat_data.get('tags', [])
            normalized['url'] = ''

        else:
            # Fallback: use filename
            normalized['title'] = file_path.stem.replace('_', ' ').title()
            normalized['date'] = datetime.fromtimestamp(file_path.stat().st_mtime)

        return normalized

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date from various formats."""
        if not date_str:
            return datetime.now()

        # Try different date formats
        formats = [
            '%Y-%m-%d',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%SZ',
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        return datetime.now()

    def _extract_tags_from_content(self, chat_data: Dict) -> List[str]:
        """Extract potential tags from chat content."""
        tags = []
        # This is a simple implementation - could be enhanced with NLP
        title = chat_data.get('title', '').lower()

        # Common topic keywords
        keywords = ['python', 'javascript', 'code', 'debug', 'help', 'api',
                   'database', 'web', 'design', 'algorithm', 'data']

        for keyword in keywords:
            if keyword in title:
                tags.append(keyword)

        return tags

    def organize_by_date(self) -> Dict[str, List[Dict]]:
        """Organize chats by year-month."""
        organized = defaultdict(list)

        for chat in self.chats:
            date_key = chat['date'].strftime('%Y-%m')
            organized[date_key].append(chat)

        # Sort by date descending
        for month_chats in organized.values():
            month_chats.sort(key=lambda x: x['date'], reverse=True)

        return dict(sorted(organized.items(), reverse=True))

    def organize_by_tags(self) -> Dict[str, List[Dict]]:
        """Organize chats by tags."""
        organized = defaultdict(list)

        for chat in self.chats:
            if chat['tags']:
                for tag in chat['tags']:
                    organized[tag].append(chat)
            else:
                organized['untagged'].append(chat)

        return dict(sorted(organized.items()))

    def generate_html(self):
        """Generate an HTML directory of all chats."""
        self.output_dir.mkdir(exist_ok=True)

        by_date = self.organize_by_date()
        by_tags = self.organize_by_tags()

        html = self._generate_html_content(by_date, by_tags)

        output_file = self.output_dir / "index.html"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        print(f"\n✓ Generated HTML directory: {output_file}")
        print(f"  Open in browser: file://{output_file.absolute()}")

    def _generate_html_content(self, by_date: Dict, by_tags: Dict) -> str:
        """Generate the HTML content."""
        html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Chat Directory</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        h1 {
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .subtitle {
            color: #7f8c8d;
            margin-bottom: 30px;
        }

        .controls {
            margin-bottom: 30px;
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }

        .search-box {
            flex: 1;
            min-width: 250px;
            padding: 10px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 5px;
            font-size: 14px;
        }

        .search-box:focus {
            outline: none;
            border-color: #3498db;
        }

        .filter-buttons {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        .btn {
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s;
        }

        .btn-primary {
            background: #3498db;
            color: white;
        }

        .btn-primary:hover {
            background: #2980b9;
        }

        .btn-secondary {
            background: #ecf0f1;
            color: #333;
        }

        .btn-secondary:hover {
            background: #d5dbdd;
        }

        .btn.active {
            background: #2c3e50;
            color: white;
        }

        .stats {
            display: flex;
            gap: 20px;
            margin-bottom: 30px;
            padding: 15px;
            background: #ecf0f1;
            border-radius: 5px;
        }

        .stat {
            text-align: center;
        }

        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
        }

        .stat-label {
            font-size: 12px;
            color: #7f8c8d;
            text-transform: uppercase;
        }

        .tags-container {
            margin-bottom: 30px;
        }

        .tag-cloud {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 10px;
        }

        .tag {
            display: inline-block;
            padding: 5px 12px;
            background: #3498db;
            color: white;
            border-radius: 15px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.3s;
        }

        .tag:hover {
            background: #2980b9;
            transform: translateY(-2px);
        }

        .tag.selected {
            background: #e74c3c;
        }

        .view-toggle {
            margin-bottom: 20px;
        }

        .section {
            margin-bottom: 40px;
        }

        .section-title {
            font-size: 20px;
            color: #2c3e50;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #ecf0f1;
        }

        .chat-list {
            display: grid;
            gap: 15px;
        }

        .chat-card {
            padding: 15px;
            border: 1px solid #e0e0e0;
            border-radius: 5px;
            transition: all 0.3s;
        }

        .chat-card:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }

        .chat-header {
            display: flex;
            justify-content: space-between;
            align-items: start;
            margin-bottom: 10px;
        }

        .chat-title {
            font-size: 16px;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 5px;
        }

        .chat-date {
            font-size: 12px;
            color: #7f8c8d;
        }

        .chat-source {
            display: inline-block;
            padding: 3px 8px;
            font-size: 11px;
            border-radius: 3px;
            font-weight: 600;
            text-transform: uppercase;
        }

        .source-claude {
            background: #f39c12;
            color: white;
        }

        .source-chatgpt {
            background: #10a37f;
            color: white;
        }

        .source-unknown {
            background: #95a5a6;
            color: white;
        }

        .chat-summary {
            font-size: 14px;
            color: #555;
            margin-bottom: 10px;
        }

        .chat-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
            margin-bottom: 10px;
        }

        .chat-tag {
            padding: 3px 8px;
            background: #ecf0f1;
            color: #555;
            border-radius: 3px;
            font-size: 11px;
        }

        .chat-links {
            display: flex;
            gap: 10px;
        }

        .chat-link {
            font-size: 13px;
            color: #3498db;
            text-decoration: none;
        }

        .chat-link:hover {
            text-decoration: underline;
        }

        .no-results {
            text-align: center;
            padding: 40px;
            color: #7f8c8d;
        }

        .hidden {
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>AI Chat Directory</h1>
        <p class="subtitle">Organized chats from Claude and ChatGPT</p>

        <div class="stats">
            <div class="stat">
                <div class="stat-value" id="total-chats">""" + str(len(self.chats)) + """</div>
                <div class="stat-label">Total Chats</div>
            </div>
            <div class="stat">
                <div class="stat-value" id="total-tags">""" + str(len(self.all_tags)) + """</div>
                <div class="stat-label">Tags</div>
            </div>
            <div class="stat">
                <div class="stat-value" id="visible-chats">""" + str(len(self.chats)) + """</div>
                <div class="stat-label">Visible</div>
            </div>
        </div>

        <div class="controls">
            <input type="text" class="search-box" id="search-box" placeholder="Search chats by title, tags, or summary...">
            <div class="filter-buttons">
                <button class="btn btn-secondary" onclick="filterBySource('all')">All</button>
                <button class="btn btn-secondary" onclick="filterBySource('claude')">Claude</button>
                <button class="btn btn-secondary" onclick="filterBySource('chatgpt')">ChatGPT</button>
            </div>
        </div>

        <div class="tags-container">
            <h3>Filter by Tags:</h3>
            <div class="tag-cloud" id="tag-cloud">
"""

        # Add tags
        for tag in sorted(self.all_tags):
            html += f'                <span class="tag" onclick="toggleTag(\'{tag}\')">{tag}</span>\n'

        html += """            </div>
        </div>

        <div class="view-toggle">
            <button class="btn btn-primary active" onclick="showView('date')">By Date</button>
            <button class="btn btn-secondary" onclick="showView('tags')">By Tags</button>
        </div>

        <div id="date-view">
"""

        # Add chats organized by date
        for month, chats in by_date.items():
            month_name = datetime.strptime(month, '%Y-%m').strftime('%B %Y')
            html += f'            <div class="section">\n'
            html += f'                <h2 class="section-title">{month_name}</h2>\n'
            html += '                <div class="chat-list">\n'

            for chat in chats:
                html += self._generate_chat_card_html(chat)

            html += '                </div>\n'
            html += '            </div>\n'

        html += """        </div>

        <div id="tags-view" class="hidden">
"""

        # Add chats organized by tags
        for tag, chats in by_tags.items():
            html += f'            <div class="section">\n'
            html += f'                <h2 class="section-title">#{tag}</h2>\n'
            html += '                <div class="chat-list">\n'

            for chat in chats:
                html += self._generate_chat_card_html(chat)

            html += '                </div>\n'
            html += '            </div>\n'

        html += """        </div>

        <div id="no-results" class="no-results hidden">
            <h3>No chats found</h3>
            <p>Try adjusting your search or filters</p>
        </div>
    </div>

    <script>
        let selectedTags = new Set();
        let currentSource = 'all';
        let searchQuery = '';

        // Search functionality
        document.getElementById('search-box').addEventListener('input', function(e) {
            searchQuery = e.target.value.toLowerCase();
            filterChats();
        });

        function toggleTag(tag) {
            if (selectedTags.has(tag)) {
                selectedTags.delete(tag);
            } else {
                selectedTags.add(tag);
            }

            updateTagUI();
            filterChats();
        }

        function updateTagUI() {
            document.querySelectorAll('.tag').forEach(tag => {
                const tagText = tag.textContent;
                if (selectedTags.has(tagText)) {
                    tag.classList.add('selected');
                } else {
                    tag.classList.remove('selected');
                }
            });
        }

        function filterBySource(source) {
            currentSource = source;

            // Update button states
            document.querySelectorAll('.filter-buttons .btn').forEach(btn => {
                btn.classList.remove('active');
                btn.classList.add('btn-secondary');
            });

            event.target.classList.add('active');
            event.target.classList.remove('btn-secondary');

            filterChats();
        }

        function filterChats() {
            const cards = document.querySelectorAll('.chat-card');
            let visibleCount = 0;

            cards.forEach(card => {
                const title = card.dataset.title.toLowerCase();
                const tags = card.dataset.tags.toLowerCase();
                const summary = card.dataset.summary.toLowerCase();
                const source = card.dataset.source;

                // Check search query
                const matchesSearch = !searchQuery ||
                    title.includes(searchQuery) ||
                    tags.includes(searchQuery) ||
                    summary.includes(searchQuery);

                // Check source filter
                const matchesSource = currentSource === 'all' || source === currentSource;

                // Check tag filter
                let matchesTags = selectedTags.size === 0;
                if (selectedTags.size > 0) {
                    const cardTags = tags.split(',').map(t => t.trim());
                    matchesTags = Array.from(selectedTags).some(tag => cardTags.includes(tag));
                }

                if (matchesSearch && matchesSource && matchesTags) {
                    card.style.display = 'block';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });

            document.getElementById('visible-chats').textContent = visibleCount;

            // Show/hide no results message
            const noResults = document.getElementById('no-results');
            if (visibleCount === 0) {
                noResults.classList.remove('hidden');
            } else {
                noResults.classList.add('hidden');
            }
        }

        function showView(view) {
            const dateView = document.getElementById('date-view');
            const tagsView = document.getElementById('tags-view');
            const buttons = document.querySelectorAll('.view-toggle .btn');

            buttons.forEach(btn => {
                btn.classList.remove('btn-primary', 'active');
                btn.classList.add('btn-secondary');
            });

            if (view === 'date') {
                dateView.classList.remove('hidden');
                tagsView.classList.add('hidden');
                buttons[0].classList.add('btn-primary', 'active');
                buttons[0].classList.remove('btn-secondary');
            } else {
                dateView.classList.add('hidden');
                tagsView.classList.remove('hidden');
                buttons[1].classList.add('btn-primary', 'active');
                buttons[1].classList.remove('btn-secondary');
            }
        }
    </script>
</body>
</html>"""

        return html

    def _generate_chat_card_html(self, chat: Dict) -> str:
        """Generate HTML for a single chat card."""
        date_str = chat['date'].strftime('%Y-%m-%d %H:%M')
        source_class = f"source-{chat['source']}"
        tags_str = ', '.join(chat['tags']) if chat['tags'] else ''

        html = f'''                    <div class="chat-card"
                         data-title="{chat['title']}"
                         data-tags="{tags_str}"
                         data-summary="{chat['summary']}"
                         data-source="{chat['source']}">
                        <div class="chat-header">
                            <div>
                                <div class="chat-title">{chat['title']}</div>
                                <div class="chat-date">{date_str}</div>
                            </div>
                            <span class="chat-source {source_class}">{chat['source']}</span>
                        </div>
'''

        if chat['summary']:
            html += f'                        <div class="chat-summary">{chat["summary"]}</div>\n'

        if chat['tags']:
            html += '                        <div class="chat-tags">\n'
            for tag in chat['tags']:
                html += f'                            <span class="chat-tag">{tag}</span>\n'
            html += '                        </div>\n'

        html += '                        <div class="chat-links">\n'
        html += f'                            <a href="{chat["file_path"]}" class="chat-link" target="_blank">View JSON</a>\n'

        if chat['url']:
            html += f'                            <a href="{chat["url"]}" class="chat-link" target="_blank">Open Chat</a>\n'

        html += '                        </div>\n'
        html += '                    </div>\n'

        return html

    def generate_summary(self):
        """Print a summary of organized chats."""
        by_date = self.organize_by_date()
        by_tags = self.organize_by_tags()

        print("\n" + "="*60)
        print("CHAT ORGANIZATION SUMMARY")
        print("="*60)

        print(f"\nTotal Chats: {len(self.chats)}")
        print(f"Total Tags: {len(self.all_tags)}")

        print("\n--- By Date ---")
        for month, chats in list(by_date.items())[:5]:
            month_name = datetime.strptime(month, '%Y-%m').strftime('%B %Y')
            print(f"  {month_name}: {len(chats)} chats")

        print("\n--- By Tags ---")
        for tag, chats in list(by_tags.items())[:10]:
            print(f"  #{tag}: {len(chats)} chats")

        print("\n--- By Source ---")
        sources = defaultdict(int)
        for chat in self.chats:
            sources[chat['source']] += 1
        for source, count in sources.items():
            print(f"  {source}: {count} chats")

        print("="*60 + "\n")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Organize Claude and ChatGPT chats by date and tags'
    )
    parser.add_argument(
        '--chats-dir',
        default='chats',
        help='Directory containing chat JSON files (default: chats)'
    )
    parser.add_argument(
        '--output-dir',
        default='organized_chats',
        help='Output directory for organized chats (default: organized_chats)'
    )

    args = parser.parse_args()

    print("AI Chat Organizer")
    print("=" * 60)

    organizer = ChatOrganizer(args.chats_dir, args.output_dir)
    organizer.load_chats()

    if not organizer.chats:
        print("\nNo chats to organize. Exiting.")
        sys.exit(1)

    organizer.generate_summary()
    organizer.generate_html()

    print("\nDone! Your chats have been organized.")


if __name__ == "__main__":
    main()
