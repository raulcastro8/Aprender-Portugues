"""Genera MP3 con Azure Speech (requiere cuenta, clave y región)."""
import os,json,pathlib,urllib.request,html,time,argparse
p=argparse.ArgumentParser();p.add_argument('--limit',type=int);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parent
units=json.loads((root/'data.js').read_text(encoding='utf8').split('=',1)[1].strip().rstrip(';'))
texts=list(dict.fromkeys([w[0] for u in units for w in u['words']]+['Queria um café, por favor.','Quanto custa?','Onde fica a estação?','Queria um bilhete.','Estou em casa.','A porta está aberta.','A reunião começa às nove.','Temos de cumprir o prazo.','Embora seja difícil, vou tentar.','Concordo com a tua perspetiva.']))
key=os.environ['AZURE_SPEECH_KEY'];region=os.environ['AZURE_SPEECH_REGION'];fail=0
for folder,voice in [('raquel','pt-PT-RaquelNeural'),('duarte','pt-PT-DuarteNeural')]:
 for t in texts[:a.limit]:
  path=root/'audio'/folder/(t.encode('utf8').hex()+'.mp3');path.parent.mkdir(parents=True,exist_ok=True)
  if path.exists() and path.stat().st_size>100:continue
  body=f'<speak version="1.0" xml:lang="pt-PT"><voice name="{voice}">{html.escape(t)}</voice></speak>'.encode()
  for attempt in range(3):
   try:
    req=urllib.request.Request(f'https://{region}.tts.speech.microsoft.com/cognitiveservices/v1',body,{'Ocp-Apim-Subscription-Key':key,'Content-Type':'application/ssml+xml','X-Microsoft-OutputFormat':'audio-24khz-48kbitrate-mono-mp3','User-Agent':'AprendePortugues'})
    with urllib.request.urlopen(req,timeout=45) as r:data=r.read()
    if len(data)<100:raise ValueError('Audio vacío')
    path.write_bytes(data);break
   except Exception as e:
    print(t,e);time.sleep(2**attempt)
  else:fail+=1
print('Fallos:',fail);raise SystemExit(bool(fail))
