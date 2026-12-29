"""Use the same receipt and build checks for both archives."""
from pathlib import Path
import runpy,sys
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    sys.path.insert(0,str(root))
    runpy.run_path(str(root/'package.py'),run_name='__main__')
