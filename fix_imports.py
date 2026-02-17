import os
from pathlib import Path

# Fix all Python files to use relative imports
files_to_fix = {
    'src/parsers/document_parser.py': [
        ('from src.utils.logger import log', 'import sys; sys.path.insert(0, str(Path(__file__).parent.parent.parent)); from src.utils.logger import log')
    ],
    'src/agents/llm_agent.py': [
        ('from config.config import settings', 'import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent.parent.parent)); from config.config import settings'),
        ('from src.utils.logger import log', 'from src.utils.logger import log')
    ],
    'src/agents/billing_automation_agent.py': [
        ('from src.parsers.document_parser import EOBParser', 'import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent.parent.parent)); from src.parsers.document_parser import EOBParser')
    ],
    'src/vector_db/vector_store.py': [
        ('from config.config import settings', 'import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent.parent.parent)); from config.config import settings'),
        ('from src.utils.logger import log', 'from src.utils.logger import log')
    ],
    'src/rules_engine/billing_rules.py': [
        ('from src.utils.logger import log', 'import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent.parent.parent)); from src.utils.logger import log')
    ]
}

for filepath, replacements in files_to_fix.items():
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Only add path insert once at the top
        if 'sys.path.insert(0' not in content:
            lines = content.split('\n')
            # Find first import
            for i, line in enumerate(lines):
                if line.startswith('import ') or line.startswith('from '):
                    lines.insert(i, 'from pathlib import Path')
                    lines.insert(i+1, 'import sys')
                    lines.insert(i+2, 'sys.path.insert(0, str(Path(__file__).parent.parent.parent))')
                    lines.insert(i+3, '')
                    break
            content = '\n'.join(lines)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f'Fixed: {filepath}')

print('\nAll files fixed!')
