"""Reader discovery must not run arbitrary project code."""
from pathlib import Path
import sys
import tempfile

scripts=Path(__file__).resolve().parents[1]/'skills/verify/scripts'
sys.path.insert(0,str(scripts))
from readers import discover, select
from outcome import verify

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp).resolve()
    root = base/'src'
    root.mkdir()
    script = root/'check.py'
    script.write_text("raise Exception()\nb = readFile(path)\na = json.loads(b)")
    (root/'create.js').write_text('new JSZip().file("test","x").generateAsync()')
    assert not discover(root,'book.epub')['candidates']
    assert discover(root,'app.json')['candidates'][0]['file']=='check.py'
    (root/'inspect.ts').write_text("await zip.loadAsync(b); zip.file(name)")
    assert discover(root,'book.epub')['candidates'][0]['file']=='inspect.ts'
    (root/'player.js').write_text("on('loadedmetadata',()=> show(video.duration))")
    assert discover(root,'clip.mp4')['candidates'][0]['file']=='player.js'
    a,b = base/'a.py',base/'b.py'
    a.write_text("if p.suffix=='.sav': raise Exception()")
    b.write_text("# if p.suffix=='.sav': pass")
    assert select(root,'out.sav',[a,b])==a
    assert select(root,'out.wav',[a,b]) is None
    b.write_bytes(a.read_bytes())
    assert verify(root,'absent','save','out.sav',{'x':1},pool=[a,b])['executed'] is False
    for bad in [script,Path('reader.py')]:
        try:
            select(root,'out.sav',[bad])
        except ValueError:
            continue
        raise AssertionError('invalid reader accepted')
print('Reader checks passed')
