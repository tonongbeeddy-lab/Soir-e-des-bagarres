# Transcription de la voix (mots minutés) -> mots.json + texte_brut.txt
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else 'medium', device='cpu', compute_type='int8')
import subprocess, numpy as np
pcm = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voix.mp3','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout, np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(pcm, language='fr', word_timestamps=True, beam_size=5, vad_filter=False)
out = []; txt = []
for s in segs:
    txt.append(s.text.strip()); print(f'[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}', flush=True)
    out += [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for w in s.words]
json.dump(out, open('mots_whisper.json', 'w'), ensure_ascii=False, indent=0)
open('texte_brut.txt', 'w').write('\n'.join(txt) + '\n')
