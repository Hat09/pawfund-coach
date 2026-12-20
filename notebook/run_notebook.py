"""Execute notebook code cells in order, embed stdout outputs back into the .ipynb.
Used because nbconvert/nbclient are not installed locally; on Kaggle the notebook
runs natively. Fails loudly on any cell error."""
import contextlib, io, sys, traceback
import nbformat as nbf

nb = nbf.read('pawfund_coach.ipynb', as_version=4)
ns = {}
count = 0
for cell in nb.cells:
    if cell.cell_type != 'code':
        continue
    count += 1
    cell.execution_count = count
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(cell.source, f'<cell {count}>', 'exec'), ns)
    except Exception:
        print(f'CELL {count} FAILED')
        traceback.print_exc()
        sys.exit(1)
    out = buf.getvalue()
    cell.outputs = [nbf.v4.new_output('stream', name='stdout', text=out)] if out else []
    print(f'--- cell {count} ok ---')
    print(out, end='')
nbf.write(nb, 'pawfund_coach.ipynb')
print('ALL CELLS OK, outputs embedded')
