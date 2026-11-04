"""Copy only the public blog files into the supported Sites static output."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
source, output = root / 'docs', root / 'dist'
assert (source / 'index.html').is_file()
assert not output.is_symlink()
if output.exists():
    shutil.rmtree(output)
shutil.copytree(source, output)
assert (output / 'index.html').read_bytes() == (source / 'index.html').read_bytes()
assert not (output / 'research').exists()
print('Prepared public blog in dist; private research records excluded.')
