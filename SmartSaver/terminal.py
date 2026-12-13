from pathlib import Path
import os,sys,subprocess
from tkinter import Tk,filedialog
base=Path(os.environ.get('CLAUDE_CONFIG_DIR',Path.home()/'.claude')).expanduser().resolve()
app=base/'smart-saver/saver.py'
if not app.exists():sys.exit('Instalá Smart Saver primero')
window=Tk()
window.withdraw()
folder=filedialog.askdirectory(title='Elegí la carpeta desde la que abrís Claude Code')
window.destroy()
if folder:subprocess.run([sys.executable,str(app),'tui'],cwd=folder)
