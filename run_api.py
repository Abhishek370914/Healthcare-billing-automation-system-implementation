import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
os.environ['PYTHONPATH'] = str(Path(__file__).parent)

import uvicorn

if __name__ == '__main__':
    uvicorn.run(
        'src.api.main:app',
        host='0.0.0.0',
        port=8000,
        reload=False
    )
